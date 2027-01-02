"""HTTP server: REST API, SSE job events and the static frontend."""
import json
import mimetypes
import os
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import compare
from webapp import config, jobs, runqueue, store


def assets_hash():
    """Short fingerprint of the static files: a tab can tell when the UI changed."""
    import hashlib
    digest = hashlib.sha1()
    for root, _dirs, files in sorted(os.walk(STATIC)):
        for name in sorted(files):
            path = os.path.join(root, name)
            st = os.stat(path)
            rel = os.path.relpath(path, STATIC)
            digest.update(f"{rel}:{st.st_mtime_ns}:{st.st_size}\n".encode())
    return digest.hexdigest()[:12]

STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
TERMINAL_STATUS = ("completed", "failed", "cancelled")


def _json_default(obj):
    return str(obj)


def python_bin():
    """The bench venv when it exists, else the interpreter running the server."""
    venv = os.path.join(store.HERE, ".benchenv", "bin", "python")
    return venv if os.path.exists(venv) else sys.executable


def resolve_key_from_env(name):
    return os.environ.get(name, "")


class App:
    def __init__(self, host=None, port=None, allow_remote=False,
                 max_body=1048576, max_sse_clients=32, ui_settings=None,
                 swap_config=None):
        self.cfg, self.config_path = config.load_config()
        if host:
            self.cfg["host"] = host
        if port:
            self.cfg["port"] = port
        if swap_config:
            self.cfg["swap_config"] = swap_config
        self.allow_remote = allow_remote
        self.max_body = max_body
        self.max_sse_clients = max_sse_clients
        self.token = secrets.token_urlsafe(24)
        self.ui_settings_path = ui_settings or config.ui_settings_path()
        self.jobs = jobs.JobManager()
        self.errors = []
        self.started = time.time()
        self.sse_clients = 0
        self.lock = threading.Lock()
        compare.SWAP_CONFIG = self.cfg.get("swap_config", "").replace(
            "~", os.path.expanduser("~"))

    def start_queue_worker(self, interval=2.0):
        def loop():
            while True:
                time.sleep(interval)
                try:
                    self.queue_tick()
                except Exception as exc:
                    self.error(exc, "queue_worker")
        threading.Thread(target=loop, daemon=True, name="run-queue").start()

    def build_step(self, req, used):
        """One run request -> a run.sh step with a unique run name inside a batch."""
        cmd, run_name = self.run_command(req)
        model = str(req.get("model") or "").strip()
        run_id = cmd[3]
        suffix = 2
        while run_name in used:
            run_id = f"{run_id}-{suffix}"
            run_name, _ = store.resolve_run(model, run_id)
            cmd = cmd[:3] + [run_id] + cmd[4:]
            suffix += 1
        used.add(run_name)
        if req.get("resume") and req.get("ctx") in (None, ""):
            saved_ctx = store.read_manifest(run_name).get("context_size")
            if saved_ctx not in (None, ""):
                req = {**req, "ctx": saved_ctx}
        env = self.run_env(req)
        order = env.get("BENCH_ORDER") or ""
        benches = [b for b in order.split(",") if b in store.BENCH_KEYS] if order \
            else list(store.BENCH_KEYS)
        return {"run_name": run_name, "model": model, "command": cmd, "env": env,
                "cwd": store.HERE, "benches": benches or list(store.BENCH_KEYS)}

    def external_run(self):
        """A run.sh started outside this server (CLI); tests isolate it away."""
        if jobs.lock_path() != os.path.join(store.HERE, jobs.BENCH_LOCK):
            return None
        return store.active_run()

    def queue_tick(self):
        """Advance the persistent queue: reconcile dead items and start armed work."""
        if self.jobs.active_job() is not None or self.external_run() is not None:
            return None
        for item in runqueue.running_items():
            run_name = item.get("run_name") or ""
            results = store.read_results(run_name) if run_name else None
            if not results and run_name and store.run_progress(run_name).get("status") == "complete":
                self._score_orphan_run(run_name)
                results = store.read_results(run_name)
            if results:
                runqueue.update(item["id"], state="done",
                                overall_acc=(results.get("overall") or {}).get("acc"),
                                finished=runqueue.now())
            else:
                runqueue.update(item["id"], state="failed", error="interrupted",
                                finished=runqueue.now())
        runqueue.finish_batch_if_done()
        if runqueue.needs_start():
            return self.start_queue_batch()
        return None

    def _score_orphan_run(self, run_name):
        try:
            subprocess.run([python_bin(), os.path.join(store.HERE, "score.py"), run_name],
                           cwd=store.HERE, env=dict(os.environ),
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600)
        except Exception as exc:
            self.error(exc, "queue_score")

    def queue_state(self):
        st = runqueue.state()
        for item in st.get("items", []):
            name = item.get("run_name") or ""
            item["run_exists"] = bool(name and os.path.isdir(os.path.join(store.RUNS, name)))
            compactions = store.read_meta(name).get("compactions") if name else None
            if compactions is None and item.get("state") == "running" and item["run_exists"]:
                compactions = store.live_compactions(name)
            item["compactions"] = compactions
        return st

    def start_queue_batch(self):
        """Build steps for every queued item and run them as one job."""
        entries = runqueue.queued_requests()
        if not entries:
            return None
        used = set()
        steps = []
        for item_id, req in entries:
            step = self.build_step(req, used)
            step["item_id"] = item_id
            steps.append(step)
        for step in steps:
            runqueue.update(step["item_id"], run_name=step["run_name"])

        def hook(phase, step, **info):
            item_id = step.get("item_id")
            if not item_id:
                return
            if phase == "start":
                runqueue.mark_running(item_id)
            elif phase == "done":
                rc = info.get("returncode")
                ok = rc == 0
                runqueue.update(item_id, state="done" if ok else "failed",
                                overall_acc=info.get("overall_acc"),
                                error="" if ok else f"exit code {rc}",
                                finished=runqueue.now())

        def done(_job):
            runqueue.finish_batch_if_done()

        try:
            return self.jobs.start_steps(steps, mode="run", kind="run", lock=True,
                                         on_done=done, step_hook=hook, auto_score=True)
        except jobs.JobBusy:
            for step in steps:
                runqueue.update(step["item_id"], run_name="")
            raise

    # ---- helpers ---------------------------------------------------------
    def error(self, exc, where):
        self.errors.append({"ts": time.time(), "where": where,
                            "error": f"{type(exc).__name__}: {exc}"})
        self.errors[:] = self.errors[-20:]

    def defaults(self):
        out = dict(config.DEFAULTS)
        out.update({k: v for k, v in self.cfg.items() if k in config.DEFAULTS})
        out["path"] = self.config_path
        return out

    def public_config(self):
        out = dict(self.cfg)
        out["model_files"] = compare.MODEL_FILES
        out["swap_models"] = sorted(compare.SWAP_MODELS)
        out["swap_config"] = compare.SWAP_CONFIG
        return {"path": self.config_path, "values": out, "defaults": self.defaults(),
                "ui_settings": self.ui_settings_path,
                "roots": {"runs": store.RUNS, "results": store.RESULTS,
                          "meta": store.META, "archive": store.PREV},
                "env": {k: bool(resolve_key_from_env(k))
                        for k in sorted(os.environ) if "KEY" in k}}

    def run_env(self, body):
        """Web form -> the environment variables run.sh reads."""
        cfg = self.defaults()
        env = dict(os.environ)
        pairs = {
            "host": "BENCH_HOST", "port": "BENCH_PORT", "scheme": "BENCH_SCHEME",
            "path_prefix": "BENCH_PATH_PREFIX", "api_key_env": "BENCH_API_KEY_ENV",
            "api_key": "BENCH_API_KEY", "api": "BENCH_API",
            "provider": "BENCH_PROVIDER", "ctx": "BENCH_CTX",
            "temperature": "BENCH_TEMPERATURE", "retries": "BENCH_RETRIES",
            "ssh_target": "BENCH_SSH_TARGET", "ssh_pass": "BENCH_SSH_PASS",
        }
        for field, name in pairs.items():
            value = body.get(field, cfg.get(field))
            if value not in (None, ""):
                env[name] = str(value)
        env["BENCH_SKIP_FILE_LOOKUP"] = "1" if _flag(body.get("skip_file_lookup", cfg.get("skip_file_lookup"))) else "0"
        seed = body.get("seed", cfg.get("seed"))
        env["BENCH_SEED"] = "" if seed in (None, "") else str(seed)
        if body.get("resume"):
            env["RESUME"] = "1"
        else:
            env.pop("RESUME", None)
        benches = body.get("benches") or cfg.get("benches")
        if benches:
            env["BENCH_ORDER"] = ",".join(benches)
        else:
            env.pop("BENCH_ORDER", None)
        return env

    def run_command(self, body):
        model = str(body.get("model") or "").strip()
        if not model:
            raise ValueError("model is required")
        run_name, run_id = store.resolve_run(model, body.get("run_id"),
                                             bool(body.get("resume")))
        note = str(body.get("note") or "")
        seed = body.get("seed", self.cfg.get("seed"))
        cmd = ["bash", os.path.join(store.HERE, "run.sh"), model, run_id, note,
               "" if seed in (None, "") else str(seed)]
        return cmd, run_name

    def endpoint(self, body):
        cfg = self.defaults()
        return {
            "scheme": body.get("scheme") or cfg.get("scheme", "http"),
            "host": body.get("host") or cfg.get("host", ""),
            "port": body.get("port") or cfg.get("port", 8080),
            "path_prefix": body.get("path_prefix") or cfg.get("path_prefix", ""),
            "api_key_env": body.get("api_key_env") or cfg.get("api_key_env", ""),
            "api_key": body.get("api_key") or cfg.get("api_key", "lmstudio"),
        }

    def key(self, body):
        return store.resolve_key(body.get("api_key_env", ""), body.get("api_key", ""),
                                 dict(os.environ))


class Handler(BaseHTTPRequestHandler):
    server_version = "quality-bench/0.1"

    @property
    def app(self):
        return self.server.app

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % args))

    # ---- plumbing --------------------------------------------------------
    def _send(self, status, body=b"", ctype="application/json", headers=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, default=_json_default).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _error(self, status, code, message, details=None):
        self._send(status, {"error": {"code": code, "message": message,
                                      "details": details or {}}})

    def _body(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > self.app.max_body:
            raise ValueError("body too large")
        raw = self.rfile.read(length) if length else b"{}"
        data = json.loads(raw or b"{}")
        if not isinstance(data, dict):
            raise ValueError("body must be a JSON object")
        return data

    def _query(self):
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
        return {k: v[-1] for k, v in query.items()}

    def _host_ok(self):
        if self.app.allow_remote:
            return True
        host = (urllib.parse.urlsplit("//" + (self.headers.get("Host") or "")).hostname
                or "").lower()
        return host in ("127.0.0.1", "localhost", "::1", "")

    def _origin_ok(self):
        origin = self.headers.get("Origin")
        if origin:
            host = (self.headers.get("Host") or "").lower()
            if urllib.parse.urlsplit(origin).netloc.lower() != host:
                return False
        return self.headers.get("Sec-Fetch-Site") in (None, "", "same-origin", "none")

    def _authorized(self):
        if not self._host_ok() or not self._origin_ok():
            return False
        if self.command in ("POST", "PUT", "DELETE"):
            if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
                return False
            return self.headers.get("X-Quality-Bench-Token") == self.app.token
        return True

    # ---- dispatch --------------------------------------------------------
    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")

    def do_PUT(self):
        self._dispatch("PUT")

    def do_DELETE(self):
        self._dispatch("DELETE")

    def do_HEAD(self):
        self._dispatch("GET")

    def _dispatch(self, method):
        try:
            if not self._authorized():
                return self._error(403, "forbidden",
                                   "request rejected by the local trust boundary")
            path = urllib.parse.urlsplit(self.path).path
            if path.startswith("/api/"):
                return self._api(method, path)
            return self._static(path)
        except json.JSONDecodeError as exc:
            return self._error(400, "invalid_json", str(exc))
        except ValueError as exc:
            return self._error(400, "invalid_request", str(exc))
        except jobs.JobBusy as exc:
            return self._error(409, "bench_busy", str(exc), exc.owner)
        except FileNotFoundError:
            return self._error(404, "not_found", "not found")
        except Exception as exc:
            self.app.error(exc, path)
            return self._error(500, "server_error", f"{type(exc).__name__}: {exc}")

    def _api(self, method, path):
        parts = urllib.parse.unquote(path).strip("/").split("/")
        q = self._query()
        if method == "GET" and parts == ["api", "health"]:
            return self._send(200, self._health())
        if method == "GET" and parts == ["api", "session"]:
            return self._send(200, {"token": self.app.token})
        if method == "GET" and parts == ["api", "config"]:
            return self._send(200, self.app.public_config())
        if method == "PUT" and parts == ["api", "config"]:
            return self._send(200, self._save_config(self._body()))
        if method == "GET" and parts == ["api", "benches"]:
            return self._send(200, {"benches": store.benches(),
                                    "order": store.BENCH_KEYS})
        if method == "GET" and parts == ["api", "models"]:
            return self._send(200, store.models_on_endpoint(
                self.app.endpoint(q)))
        if method == "POST" and parts == ["api", "models"]:
            return self._send(200, store.models_on_endpoint(
                self.app.endpoint(self._body())))
        if method == "POST" and parts == ["api", "plan"]:
            return self._send(200, self._plan(self._body()))
        if method == "POST" and parts == ["api", "runs"]:
            return self._start_run(self._body())

        if method == "GET" and parts == ["api", "queue"]:
            return self._send(200, self.app.queue_state())
        if method == "POST" and parts == ["api", "queue", "add"]:
            return self._queue_add(self._body())
        if method == "POST" and parts == ["api", "queue", "remove"]:
            return self._queue_remove(self._body())
        if method == "POST" and parts == ["api", "queue", "clear"]:
            return self._send(200, runqueue.clear())
        if method == "POST" and parts == ["api", "queue", "start"]:
            return self._queue_start(self._body())
        if method == "POST" and parts == ["api", "queue", "cancel"]:
            return self._send(200, self._queue_cancel(self._body()))
        if method == "POST" and parts == ["api", "queue", "reorder"]:
            return self._send(200, self._queue_reorder(self._body()))
        if method == "GET" and parts == ["api", "jobs"]:
            return self._send(200, {"jobs": self.app.jobs.recent()})
        if method == "GET" and len(parts) == 4 and parts[:2] == ["api", "jobs"] \
                and parts[3] == "events":
            return self._events(parts[2])
        if method == "POST" and len(parts) == 4 and parts[:2] == ["api", "jobs"] \
                and parts[3] == "cancel":
            job = self.app.jobs.get(parts[2])
            if job is None:
                return self._error(404, "not_found", "job not found")
            ok = self.app.jobs.cancel(parts[2])
            return self._send(200, {"cancelled": True}) if ok else self._error(
                409, "job_not_running", f"job is already {job.status}")
        if method == "GET" and len(parts) == 3 and parts[:2] == ["api", "jobs"]:
            job = self.app.jobs.get(parts[2])
            return self._send(200, job.public()) if job \
                else self._error(404, "not_found", "job not found")
        if method == "GET" and parts == ["api", "active"]:
            active = self._active_run()
            job = self.app.jobs.active_job()
            if job is not None and job.status not in ("queued", "running"):
                job = None
            job_public = None if job is None else {
                "job_id": job.job_id, "mode": job.mode,
                "run_name": job.run_name, "status": job.status,
                "queue": job.queue_public()}
            queued = [i for i in runqueue.state()["items"] if i["state"] == "queued"]
            return self._send(200, {"run": active,
                                    "recent": None if active
                                    else store.recent_partial_run(),
                                    "job": job_public,
                                    "pending": [{"id": i["id"], "run_name": i["run_name"],
                                                 "model": i["model"], "note": i["note"]}
                                                for i in queued],
                                    "busy": bool(active or job_public)})
        if method == "GET" and len(parts) == 4 and parts[:2] == ["api", "runs"] \
                and parts[3] == "progress":
            return self._send(200, self._run_progress(parts[2]))
        if method == "GET" and len(parts) == 4 and parts[:2] == ["api", "runs"] \
                and parts[3] == "curve":
            name = parts[2]
            if not os.path.isdir(os.path.join(store.RUNS, name)):
                raise FileNotFoundError(name)
            return self._send(200, store.curve_data(name))
        if method == "GET" and len(parts) == 4 and parts[:2] == ["api", "runs"] \
                and parts[3] == "log":
            name = parts[2]
            if not os.path.isdir(os.path.join(store.RUNS, name)):
                raise FileNotFoundError(name)
            return self._send(200, store.log_tail(
                name, bench=q.get("bench"),
                limit=min(int(q.get("limit") or 300), 5000)))
        if method == "GET" and parts == ["api", "runs"]:
            runs = store.list_runs(q=q.get("q"), status=q.get("status"),
                                   model=q.get("model"), scored=_bool(q.get("scored")))
            active = store.active_run()
            for row in runs:
                row["active"] = bool(active and active["run_name"] == row["run_name"])
            return self._send(200, {"runs": runs})
        if parts[:2] == ["api", "runs"]:
            return self._run_api(method, parts, q)
        if method == "GET" and parts == ["api", "compare"]:
            return self._send(200, {"benches": store.SCORE_BENCHES,
                                    "labels": store.SCORE_LABEL,
                                    "rows": store.compare_rows()})
        if method == "POST" and parts == ["api", "compare"]:
            return self._send(200, {"text": _capture(["python3", "compare.py"])})
        if method == "GET" and parts == ["api", "dashboard"]:
            names = [n for n in (q.get("runs") or "").split(",") if n]
            out = {"runs": store.dashboard_runs(names) if names else []}
            if q.get("candidates") != "0":
                out["candidates"] = store.dashboard_candidates()
            return self._send(200, out)
        if method == "GET" and parts == ["api", "report"]:
            return self._send(200, {"reports": store.report_data()})
        if method == "POST" and parts == ["api", "report"]:
            return self._send(200, {"text": _capture(["python3", "report.py"])})
        if method == "POST" and parts == ["api", "score"]:
            return self._send(202, self._score(self._body()))
        if method == "POST" and parts == ["api", "verify"]:
            body = self._body()
            run_name = str(body.get("run_name") or "")
            if not run_name:
                raise ValueError("run_name is required")
            return self._send(202, self._start("verify", run_name,
                                               [python_bin(), "verify.py", run_name]))
        if method == "POST" and parts == ["api", "clean"]:
            return self._send(202, self._clean(self._body()))
        if method == "GET" and parts == ["api", "archive"]:
            return self._send(200, {"runs": store.archived_runs()})
        if method == "POST" and parts == ["api", "restore"]:
            return self._send(200, self._restore(self._body()))
        if method == "POST" and parts[:2] == ["api", "prepare"]:
            return self._send(202, self._prepare(parts[2]))
        if method == "GET" and parts == ["api", "ui-settings"]:
            return self._send(200, config.load_ui_settings(self.app.ui_settings_path))
        if method == "POST" and parts == ["api", "ui-settings"]:
            return self._send(200, config.save_ui_settings(self._body(),
                                                            self.app.ui_settings_path))
        if method == "GET" and parts == ["api", "diagnostics"]:
            return self._send(200, {"errors": self.app.errors,
                                    "jobs": self.app.jobs.recent(),
                                    "python": python_bin(),
                                    "root": store.HERE})
        return self._error(404, "not_found", f"unknown endpoint {path}")

    # ---- endpoints -------------------------------------------------------
    def _health(self):
        active = [j for j in self.app.jobs.jobs.values() if j.status == "running"]
        return {"status": "ok", "version": "0.1.0",
                "python": sys.version.split()[0], "root": store.HERE,
                "assets": assets_hash(),
                "uptime_s": round(time.time() - self.app.started, 1),
                "runs": len(store.known_runs()),
                "scored": len([n for n in store.known_runs()
                               if store.read_results(n)]),
                "active_jobs": len(active),
                "last_error": self.app.errors[-1] if self.app.errors else None}

    def _save_config(self, body):
        values = body.get("values")
        if not isinstance(values, dict):
            raise ValueError("config values must be an object")
        path = self.app.config_path or os.path.join(store.HERE, "quality-bench.json")
        allowed = set(config.DEFAULTS)
        unknown = set(values) - allowed
        if unknown:
            raise ValueError(f"unknown field(s): {', '.join(sorted(unknown))}")
        config.write_json_atomic(path, values)
        self.app.cfg, self.app.config_path = config.load_config(path)
        return {"saved": path, "values": self.app.public_config()["values"]}

    def _plan(self, body):
        cmd, run_name = self.app.run_command(body)
        env = self.app.run_env(body)
        names = ["BENCH_HOST", "BENCH_PORT", "BENCH_SCHEME", "BENCH_PATH_PREFIX",
                 "BENCH_API_KEY_ENV", "BENCH_API", "BENCH_PROVIDER", "BENCH_CTX",
                 "BENCH_SEED", "BENCH_TEMPERATURE", "BENCH_RETRIES",
                 "BENCH_ORDER", "RESUME", "BENCH_SKIP_FILE_LOOKUP"]
        public = {"command": cmd, "run_name": run_name,
                  "env": {k: env.get(k, "") for k in names},
                  "benches": [b for b in store.BENCH_KEYS
                              if b in (body.get("benches")
                                       or self.app.cfg.get("benches")
                                       or store.BENCH_KEYS)]}
        info = self._endpoint_info(body, quiet=True)
        public["endpoint"] = info
        return public

    def _endpoint_info(self, body, quiet=False):
        try:
            data = store.models_on_endpoint(self.app.endpoint(body), timeout=8)
        except Exception as exc:
            if quiet:
                return {"target": "", "ok": False, "error": str(exc)}
            raise
        model = str(body.get("model") or "")
        match = [m for m in data["models"] if m["id"] == model]
        return {"target": data["target"], "ok": True,
                "models": len(data["models"]),
                "model_found": bool(match),
                "context_length": match[0]["context_length"] if match else ""}

    def _start(self, mode, run_name, cmd, env=None, cwd=store.HERE, lock=False,
               benches=None):
        env = env or dict(os.environ)
        job = self.app.jobs.start(mode, run_name, cmd, env, cwd, lock=lock,
                                  benches=benches)
        return {**job.public(),
                "events_url": f"/api/jobs/{job.job_id}/events"}

    def _ensure_no_external_run(self):
        """A run.sh started outside the web server holds no lock file: refuse to start."""
        if self.app.jobs.active_job() is not None:
            return
        run = self.app.external_run()
        if run:
            raise jobs.JobBusy({"client": "cli", "run_name": run["run_name"],
                                "host": "local"})

    def _start_run(self, body):
        step = self.app.build_step(body, set())
        self._ensure_no_external_run()
        active = self.app.jobs.active_job()
        if active is not None:
            raise jobs.JobBusy({"client": "web", "run_name": active.run_name,
                                "pid": os.getpid(), "host": socket.gethostname()})
        run_id = step["command"][3] if len(step.get("command") or []) > 3 else ""
        item = runqueue.begin_run(body, step["run_name"], run_id)

        def hook(phase, step, **info):
            if phase != "done":
                return
            rc = info.get("returncode")
            ok = rc == 0
            runqueue.update(item["id"], state="done" if ok else "failed",
                            overall_acc=info.get("overall_acc"),
                            error="" if ok else f"exit code {rc}",
                            finished=runqueue.now())

        try:
            job = self.app.jobs.start_steps([step], mode="run", kind="run", lock=True,
                                            auto_score=True, step_hook=hook)
        except Exception as exc:
            runqueue.update(item["id"], state="failed", error=str(exc),
                            finished=runqueue.now())
            raise
        return self._send(202, {**job.public(),
                                "events_url": f"/api/jobs/{job.job_id}/events"})

    def _queue_add(self, body):
        item = runqueue.add(body.get("run"))
        if self.app.jobs.active_job() is not None or self.app.external_run() is not None:
            runqueue.arm(True)
        return self._send(200, {"item": item, **runqueue.state()})

    def _queue_remove(self, body):
        removed = runqueue.remove(str(body.get("id") or ""))
        return self._send(200, {"removed": removed, **runqueue.state()})

    def _queue_start(self, body):
        if not runqueue.queued_requests():
            raise ValueError("queue is empty")
        runqueue.arm(True)
        job = None
        if self.app.jobs.active_job() is None and self.app.external_run() is None:
            job = self.app.start_queue_batch()
        if job is None:
            return self._send(202, {"started": False, "armed": True, **runqueue.state()})
        return self._send(202, {**job.public(), "started": True,
                                "events_url": f"/api/jobs/{job.job_id}/events"})

    def _queue_reorder(self, body):
        state = runqueue.move(str(body.get("id") or ""), str(body.get("direction") or ""))
        order_ids = [i["id"] for i in state["items"] if i.get("state") == "queued"]
        self.app.jobs.reorder_steps(order_ids)
        return state

    def _queue_cancel(self, body):
        state = runqueue.arm(False)
        cancelled = False
        job = self.app.jobs.active_job()
        if job is not None and job.status in ("queued", "running"):
            cancelled = self.app.jobs.cancel(job.job_id)
        else:
            run = self.app.external_run()
            if run:
                try:
                    pid = int(run["pid"])
                    if os.getpgid(pid) == pid:
                        os.killpg(pid, signal.SIGTERM)
                    else:
                        os.kill(pid, signal.SIGTERM)
                    cancelled = True
                except OSError:
                    pass
        return {"cancelled": cancelled, **state}

    def _score(self, body):
        run_name = str(body.get("run_name") or body.get("model") or "").strip()
        if not run_name:
            raise ValueError("model or run_name is required")
        candidates = [n for n in store.known_runs()
                      if n == run_name or n.startswith(run_name + "_")]
        if not candidates:
            raise FileNotFoundError(f"no run matching {run_name}")
        if len(candidates) > 1:
            # score.py resolves a bare model name to the newest run; mirror it
            candidates.sort(key=lambda n: os.path.getmtime(
                os.path.join(store.RUNS, n, "answers.json")
            ) if os.path.exists(os.path.join(store.RUNS, n, "answers.json"))
                else os.path.getmtime(os.path.join(store.RUNS, n)), reverse=True)
            run_name = candidates[0]
        cmd = [python_bin(), os.path.join(store.HERE, "score.py"), run_name]
        return {**self._start("score", run_name, cmd), "run_name": run_name}

    def _clean(self, body):
        names = body.get("runs") or []
        if body.get("all"):
            names = store.known_runs()
        if not names:
            raise ValueError("no run(s) given")
        cmd = [python_bin(), os.path.join(store.HERE, "clean.py")] + list(names) + \
              ["--yes"] + (["--purge"] if body.get("purge") else [])
        return self._start("clean", "+".join(names), cmd)

    def _prepare(self, script):
        allowed = {"prepare.py", "prepare_extra.py", "prepare_terminal.py",
                   "prepare_terminal_hard.py", "prepare_classeval.py",
                   "prepare_polyglot.py", "download.py"}
        name = script if script.endswith(".py") else f"{script}.py"
        if name not in allowed:
            raise ValueError(f"script is not whitelisted: {script}")
        path = os.path.join(store.HERE, name)
        if not os.path.exists(path):
            raise FileNotFoundError(name)
        return self._start("prepare", name, [python_bin(), path])

    def _restore(self, body):
        name = str(body.get("run_name") or "")
        source = os.path.join(store.PREV, "runs", name)
        if not os.path.isdir(source):
            raise FileNotFoundError(name)
        moved = [os.path.relpath(source, store.HERE)]
        shutil.move(source, os.path.join(store.RUNS, name))
        for kind, sub in (("results", "results"), ("meta", "meta")):
            archived = os.path.join(store.PREV, kind, f"{kind}_{name}.json")
            if os.path.exists(archived):
                os.makedirs(os.path.join(store.HERE, kind), exist_ok=True)
                shutil.move(archived, os.path.join(store.HERE, kind,
                                                  f"{kind}_{name}.json"))
                moved.append(f"{kind}/{kind}_{name}.json")
        return {"restored": name, "moved": moved}

    def _bench_keys(self, run_name):
        """Selected benches of a run: the tracked job's, else the run.sh environment."""
        job = self.app.jobs.active_job()
        if job and job.run_name == run_name and job.bench_keys:
            return job.bench_keys
        active = store.active_run()
        if active and active["run_name"] == run_name and active.get("benches"):
            return active["benches"]
        return None

    def _run_progress(self, run_name):
        run_dir = os.path.join(store.RUNS, run_name)
        if not os.path.isdir(run_dir):
            raise FileNotFoundError(run_name)
        active = store.active_run()
        running = bool(active and active["run_name"] == run_name)
        return store.progress_snapshot(run_name, self._bench_keys(run_name), active=running)

    def _active_run(self):
        active = store.active_run()
        if not active:
            return None
        name = active["run_name"]
        if not os.path.isdir(os.path.join(store.RUNS, name)):
            return None
        snapshot = store.progress_snapshot(name, active.get("benches"), active=True)
        result = store.read_results(name)
        manifest = store.read_manifest(name)
        snapshot["scored"] = bool(result)
        snapshot["model"] = active["model"]
        snapshot["run_id"] = active["run_id"]
        snapshot["seed"] = manifest.get("seed", "")
        snapshot["resume"] = bool(active["run_id"])
        return snapshot

    def _run_api(self, method, parts, q):
        if method != "GET":
            return self._error(405, "method_not_allowed", "method not allowed")
        name = parts[2] if len(parts) > 2 else q.get("name")
        if len(parts) == 4 and parts[2] in ("compare", "report", "export"):
            action = parts[2]
            run_name = parts[3]
            entry = store.run_detail(run_name)
            if action == "export":
                return self._send(200, entry, "application/json", {
                    "Content-Disposition": f'attachment; filename="{run_name}.json"'})
            if action == "compare":
                rows = {r["run_name"]: r for r in store.compare_rows()
                        if r["run_name"] == run_name}
                return self._send(200, {"rows": rows})
            return self._send(200, {"reports": [r for r in store.report_data()
                                                if r["run_name"] == run_name]})
        if len(parts) == 5 and parts[3] == "questions":
            bench = parts[4]
            if bench not in store.BENCH_KEYS:
                raise ValueError(f"unknown bench: {bench}")
            rows, total = store.question_rows(
                name, bench, limit=min(int(q.get("limit") or 200), 1000),
                offset=int(q.get("offset") or 0), only_missing=_bool(q.get("missing")))
            return self._send(200, {"run_name": name, "bench": bench, "rows": rows,
                                    "total": total, "label": store.BENCH_LABEL[bench]})
        entry = store.run_detail(name)
        active = store.active_run()
        entry["active"] = bool(active and active["run_name"] == name)
        if len(parts) == 5 and parts[3] == "answers":
            bench = parts[4]
            if bench not in store.BENCH_KEYS:
                raise ValueError(f"unknown bench: {bench}")
            run_dir = os.path.join(store.RUNS, name)
            if bench == "humaneval":
                path = os.path.join(run_dir, "solutions.py")
                entry["content"] = open(path, encoding="utf-8").read() \
                    if os.path.exists(path) else ""
            elif bench in store.AGENT_BENCHES:
                entry["content"] = _concat_outputs(run_dir, bench,
                                                   int(q.get("limit") or 20))
            else:
                answers_path = os.path.join(run_dir, "answers.json")
                data = store._json(answers_path) if os.path.exists(answers_path) else {}
                entry["content"] = json.dumps(data.get(bench, {}), indent=1,
                                              ensure_ascii=False)
            return self._send(200, entry)
        return self._send(200, entry)

    def _events(self, job_id):
        job = self.app.jobs.get(job_id)
        if not job:
            return self._error(404, "not_found", "job not found")
        with self.app.lock:
            if self.app.sse_clients >= self.app.max_sse_clients:
                return self._error(429, "too_many_streams", "too many SSE clients")
            self.app.sse_clients += 1
        try:
            last = int(self.headers.get("Last-Event-ID") or 0)
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "close")
            self.close_connection = True
            self.end_headers()
            while True:
                events = job.events_since(last, timeout=15)
                if not events:
                    self.wfile.write(b": keep-alive\n\n")
                    self.wfile.flush()
                for ev in events:
                    last = ev["seq"]
                    data = json.dumps(ev, default=_json_default)
                    self.wfile.write(
                        f"id: {last}\nevent: {ev['type']}\ndata: {data}\n\n".encode())
                self.wfile.flush()
                if job.status in TERMINAL_STATUS:
                    events = job.events_since(last, timeout=0)
                    for ev in events:
                        last = ev["seq"]
                        data = json.dumps(ev, default=_json_default)
                        self.wfile.write(
                            f"id: {last}\nevent: {ev['type']}\ndata: {data}\n\n".encode())
                    self.wfile.flush()
                    break
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            with self.app.lock:
                self.app.sse_clients -= 1

    # ---- static ----------------------------------------------------------
    def _static(self, path):
        if path in ("", "/"):
            path = "/index.html"
        rel = path.lstrip("/")
        target = os.path.realpath(os.path.join(STATIC, rel))
        root = os.path.realpath(STATIC)
        if not (target == root or target.startswith(root + os.sep)) or not os.path.isfile(target):
            return self._error(404, "not_found", "not found")
        ctype = mimetypes.guess_type(target)[0] or "application/octet-stream"
        with open(target, "rb") as f:
            body = f.read()
        if os.path.basename(target) == "index.html":
            body = body.replace(b"__QB_TOKEN__", self.app.token.encode())
            body = body.replace(b"__QB_ASSETS__", assets_hash().encode())
        self._send(200, body, ctype, {
            "Cache-Control": "no-store",
            "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; "
                                       "style-src 'self' 'unsafe-inline'; script-src 'self'; "
                                       "connect-src 'self'"})


def _flag(value):
    return value not in (None, "", False, 0, "0", "false", "False")


def _bool(value):
    return None if value in (None, "", "any") else value in ("1", "true", "True", "yes")


def _capture(cmd):
    """Run a CLI script and return its stdout, so the web shows CLI output."""
    proc = subprocess.run(cmd, cwd=store.HERE, capture_output=True, text=True,
                          timeout=180)
    return proc.stdout + (("\n" + proc.stderr) if proc.stderr else "")


def _concat_outputs(run_dir, bench, limit):
    import glob as _glob
    out = []
    for path in sorted(_glob.glob(os.path.join(run_dir, bench, "*.txt")))[:limit]:
        with open(path, encoding="utf-8") as f:
            out.append(f"# {os.path.basename(path)}\n{f.read().strip()}")
    return "\n\n".join(out)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
