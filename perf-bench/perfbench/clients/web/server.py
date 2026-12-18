"""Dependency-free HTTP server for the perf-bench web UI."""
from __future__ import annotations

import argparse
import glob
import json
import mimetypes
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import traceback
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from perfbench import config, engine, history, journal, locking, models, options
from perfbench import plan as plan_mod
from perfbench import profiles, results, runqueue, summary, ui_settings
from perfbench.jobs import Job, JobManager

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
STATIC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
TERMINAL = ("completed", "failed", "cancelled", "partial")


def assets_hash() -> str:
    """Short fingerprint of the static files: an open tab can tell when the UI changed."""
    import hashlib
    digest = hashlib.sha1()
    for root, _dirs, files in sorted(os.walk(STATIC)):
        for name in sorted(files):
            if name.endswith(".pyc") or "__pycache__" in root:
                continue
            path = os.path.join(root, name)
            st = os.stat(path)
            digest.update(f"{os.path.relpath(path, STATIC)}:{st.st_mtime_ns}:{st.st_size}\n".encode())
    return digest.hexdigest()[:12]


def _json_default(obj):
    return str(obj)


def _redact(value):
    if isinstance(value, dict):
        return {k: ("***" if k in ("api_key", "authorization") else _redact(v))
                for k, v in value.items()}
    if isinstance(value, list):
        return [_redact(v) for v in value]
    return value


class _CommandPlan:
    def __init__(self, cmd: list[str], out_dir: str):
        self.cmd = cmd
        self.out_dir = out_dir

    def public(self) -> dict:
        return {"command": self.cmd}


class App:
    def __init__(self, cfg: dict, config_path: str | None, roots: list[str],
                 allow_remote: bool = False, allow_literal_key: bool = False,
                 profile_dirs: list[str] | None = None, max_body: int = 1048576,
                 max_sse_clients: int = 64, job_buffer: int = 2000,
                 ui_settings_path: str | None = None):
        self.cfg = cfg
        self.config_path = config_path
        self.roots = [os.path.abspath(r) for r in roots]
        self.allow_remote = allow_remote
        self.allow_literal_key = allow_literal_key
        self.max_body = max_body
        self.max_sse_clients = max_sse_clients
        self.token = secrets.token_urlsafe(24)
        self.profile_roots = [HERE] + [os.path.abspath(p) for p in (profile_dirs or [])]
        self.ui_settings_path = ui_settings_path or ui_settings.default_path()
        self.history = history.History(self.roots)
        self.jobs = JobManager(self.roots[0], max_events=job_buffer)
        self.errors: list[dict] = []
        self.started = time.time()
        self.sse_clients = 0
        self.lock = threading.Lock()
        self.presets = config.load_presets(cfg, HERE)
        self.recovered = self.jobs.recover()
        self.queue_thread = None

    def root_path(self, name: str) -> str | None:
        for n, p in self.history.root_names().items():
            if n == name:
                return p
        return None

    def error(self, exc: Exception, where: str):
        self.errors.append({"ts": time.time(), "where": where,
                            "error": f"{type(exc).__name__}: {exc}"})
        self.errors[:] = self.errors[-20:]

    def effective_defaults(self) -> dict:
        """Form defaults resolved exactly like an empty run request would be."""
        try:
            p = plan_mod.build({}, self.cfg, self.presets, root=HERE,
                               config_path=self.config_path, out_root=self.roots[0])
            if not self.cfg.get("out"):
                p.out_dir = self.roots[0]
            t = p.targets[0]
            return {
                "host": t.get("host", "127.0.0.1"),
                "port": t.get("port", 8080),
                "scheme": t.get("scheme", "http"),
                "path_prefix": t.get("path_prefix", ""),
                "model": t.get("model", ""),
                "api_key_env": t.get("api_key_env", ""),
                "tests": [s.name for s in p.suites],
                "tag": p.tag,
                "depths": p.params["depths"],
                "pp_sizes": p.params["pp_sizes"],
                "prompt_tokens": p.params["prompt_tokens"],
                "out": p.out_dir,
                "gpu": p.gpu,
                "repeat": p.params["repeat"],
                "timeout": p.timeout,
            }
        except Exception:
            d = dict(options.DEFAULTS)
            d["out"] = self.roots[0]
            return d

    def build_plan(self, body: dict):
        allowed = {o.name for o in options.OPTIONS} | {"profile", "config"}
        unknown = set(body) - allowed
        if unknown:
            raise ValueError(f"unknown field(s): {', '.join(sorted(unknown))}")
        if body.get("api_key") and not self.allow_literal_key:
            raise ValueError("literal api_key is disabled; use api_key_env or "
                             "start the server with --allow-literal-key")
        cfg = dict(self.cfg)
        profile = body.get("profile") or body.get("config")
        config_path = self.config_path
        if profile:
            path = profiles.resolve(str(profile), self.profile_roots)
            if not path:
                raise plan_mod.PlanError(f"unknown profile: {profile}", "profile")
            config_path = path
            cfg = config.load_config(path)
        req = {k: v for k, v in body.items() if k not in ("profile", "config")}
        plan = plan_mod.build(req, cfg, self.presets, root=HERE,
                              config_path=config_path,
                              out_root=self.roots[0])
        if not body.get("out") and not cfg.get("out"):
            plan.out_dir = self.roots[0]
        swap_dir = config.llama_swap_dir(self.cfg)
        if swap_dir:
            for target in plan.targets:
                target["llama_swap_dir"] = swap_dir
        return plan

    # ---- persistent run queue -------------------------------------------
    def start_queue_worker(self, interval: float = 2.0) -> None:
        def loop():
            while True:
                time.sleep(interval)
                try:
                    self.queue_tick()
                except Exception as exc:
                    self.error(exc, "queue_worker")

        self.queue_thread = threading.Thread(target=loop, daemon=True, name="run-queue")
        self.queue_thread.start()

    def queue_tick(self) -> None:
        """Reconcile dead queue jobs and start armed work when the bench is idle."""
        for item in runqueue.running_items():
            job = self.jobs.get(item.get("job_id") or "")
            if job is not None and job.status not in TERMINAL:
                continue
            if job is not None:
                self._queue_item_done(item["id"], job)
            else:
                runqueue.update(item["id"], state="failed", error="interrupted",
                                finished=runqueue.now())
        runqueue.finish_batch_if_done()
        if runqueue.needs_start() and self.jobs.active_benchmark is None:
            try:
                self.start_queue_batch()
            except locking.BenchmarkBusy:
                pass

    def start_queue_batch(self) -> dict:
        """Start the first queued request as a benchmark job."""
        while True:
            queued = runqueue.queued_requests()
            if not queued:
                runqueue.finish_batch_if_done()
                return {"started": False, "job": None, "queue": runqueue.state()}
            item_id, request = queued[0]
            try:
                plan = self.build_plan(request)
            except Exception as exc:
                runqueue.update(item_id, state="failed", error=str(exc)[:300],
                                finished=runqueue.now())
                continue
            try:
                def on_start(job, iid=item_id):
                    runqueue.update(iid, state="running", started=runqueue.now(),
                                    job_id=job.job_id, run_id=job.run_id)

                def on_done(job, iid=item_id):
                    self._queue_item_done(iid, job)

                job = self.jobs.start_bench(plan, on_start=on_start, on_done=on_done)
            except locking.BenchmarkBusy:
                raise
            except Exception as exc:
                runqueue.update(item_id, state="failed", error=str(exc)[:300],
                                finished=runqueue.now())
                continue
            return {"started": True, "job": job.public(), "queue": runqueue.state()}

    def _queue_item_done(self, item_id: str, job) -> None:
        metrics = history.metrics(job.rows or [])
        ok = job.status == "completed"
        error = ""
        if not ok:
            error = (job.error or {}).get("message") or job.status or "failed"
        runqueue.update(
            item_id,
            state="done" if ok else "failed",
            run_id=job.run_id,
            job_id=job.job_id,
            finished=runqueue.now(),
            decode_tps=metrics.get("decode_tps"),
            prefill_tps=metrics.get("prefill_tps"),
            mtp_acc=metrics.get("mtp_acc"),
            health_ok=metrics.get("health_ok"),
            error=error,
        )

    def queue_add(self, body: dict) -> dict:
        req = body.get("run")
        if not isinstance(req, dict):
            raise ValueError("run must be an object")
        req = dict(req)
        if req.get("dry_run"):
            raise ValueError("queued runs cannot be dry_run")
        plan = self.build_plan(req)
        pub = plan.public()
        target_info = pub["targets"][0] if pub.get("targets") else {}
        scheme = target_info.get("scheme", "http")
        host = target_info.get("host", "")
        port = target_info.get("port", "")
        prefix = target_info.get("path_prefix", "") or ""
        target = f"{scheme}://{host}:{port}{prefix}" if host else ""
        item = runqueue.add(req, {
            "model": str(target_info.get("model") or req.get("model") or ""),
            "target": target,
            "tests": list(pub.get("suites") or []),
            "tag": plan.tag or req.get("tag") or "",
            "note": str(req.get("note") or ""),
        })
        return {"item": item, **runqueue.state()}

    def queue_start(self) -> dict:
        if not runqueue.queued_requests():
            raise ValueError("queue is empty")
        runqueue.arm(True)
        try:
            res = self.start_queue_batch()
        except locking.BenchmarkBusy:
            return {"started": False, "armed": True, "job": None,
                    "queue": runqueue.state()}
        return {"started": bool(res.get("started")), "armed": True,
                "job": res.get("job"), "queue": res.get("queue") or runqueue.state()}

    def active_state(self) -> dict:
        active = None
        for job in sorted(self.jobs.jobs.values(), key=lambda j: j.created_at, reverse=True):
            if job.status in ("queued", "running"):
                active = job
                break
        return {"busy": active is not None,
                "job": active.public() if active else None,
                "queue": runqueue.state()}

    def public_config(self) -> dict:
        safe = _redact(self.cfg)
        return {"path": self.config_path, "values": safe,
                "defaults": self.effective_defaults(),
                "load": self.cfg.get("load") if isinstance(
                    self.cfg.get("load"), dict) else {},
                "ui_settings": self.ui_settings_path,
                "roots": self.roots, "profiles": profiles.discover(self.profile_roots),
                "presets": self.presets}


class Handler(BaseHTTPRequestHandler):
    server_version = "perf-bench/0.2"

    @property
    def app(self) -> App:
        return self.server.app

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % args))

    # ---- helpers ---------------------------------------------------------
    def _send(self, status: int, body=b"", ctype="application/json", headers=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, default=_json_default).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _error(self, status: int, code: str, message: str, details=None):
        self._send(status, {"error": {"code": code, "message": message,
                                      "details": details or {}}})

    def _query(self) -> dict:
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
        return {k: v[-1] for k, v in q.items()}

    def _segments(self) -> list[str]:
        raw = urllib.parse.urlsplit(self.path).path.split("/")
        return [urllib.parse.unquote(s) for s in raw]

    def _body(self) -> dict:
        length = int(self.headers.get("Content-Length") or 0)
        if length > self.app.max_body:
            raise ValueError("body too large")
        raw = self.rfile.read(length) if length else b"{}"
        data = json.loads(raw or b"{}")
        if not isinstance(data, dict):
            raise ValueError("body must be a JSON object")
        return data

    def _host_ok(self) -> bool:
        if self.app.allow_remote:
            return True
        raw = self.headers.get("Host") or ""
        host = (urllib.parse.urlsplit("//" + raw).hostname or "").lower()
        return host in ("127.0.0.1", "localhost", "::1", "")

    def _origin_ok(self) -> bool:
        origin = self.headers.get("Origin")
        if origin:
            host = (self.headers.get("Host") or "").lower()
            if urllib.parse.urlsplit(origin).netloc.lower() != host:
                return False
        site = self.headers.get("Sec-Fetch-Site")
        return site in (None, "", "same-origin", "none")

    def _authorized(self) -> bool:
        if not self._host_ok() or not self._origin_ok():
            return False
        if self.command in ("POST", "PUT", "PATCH", "DELETE"):
            if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
                return False
            return self.headers.get("X-Perf-Bench-Token") == self.app.token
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

    def _dispatch(self, method: str):
        try:
            if not self._authorized():
                return self._error(403, "forbidden", "request rejected by the local trust boundary")
            path = urllib.parse.urlsplit(self.path).path
            if path.startswith("/api/"):
                return self._api(method, path)
            return self._static(path)
        except json.JSONDecodeError as exc:
            return self._error(400, "invalid_json", str(exc))
        except ValueError as exc:
            return self._error(400, "invalid_request", str(exc))
        except plan_mod.PlanError as exc:
            return self._error(400, "invalid_plan", str(exc), {"field": exc.field})
        except locking.BenchmarkBusy as exc:
            return self._error(409, "benchmark_busy", str(exc), exc.owner)
        except FileNotFoundError:
            return self._error(404, "not_found", "not found")
        except Exception as exc:  # keep the server alive
            self.app.error(exc, path)
            return self._error(500, "server_error", f"{type(exc).__name__}: {exc}")

    def _api(self, method: str, path: str):
        seg = self._segments()
        q = self._query()
        # /api/<...>
        parts = seg[2:]
        if method == "GET" and parts == ["health"]:
            return self._send(200, self._health())
        if method == "GET" and parts == ["session"]:
            return self._send(200, {"token": self.app.token})
        if method == "GET" and parts == ["options"]:
            return self._send(200, options.schema())
        if method == "GET" and parts == ["config"]:
            return self._send(200, self.app.public_config())
        if method == "GET" and parts == ["profiles"]:
            return self._send(200, {"profiles": profiles.discover(self.app.profile_roots)})
        if method == "GET" and parts == ["ui-settings"]:
            return self._send(200, ui_settings.load(self.app.ui_settings_path))
        if method == "POST" and parts == ["ui-settings"]:
            return self._send(200, ui_settings.save(self._body(),
                                                    self.app.ui_settings_path))
        if method == "GET" and parts == ["targets"]:
            return self._send(200, {"targets": [
                {"name": k, **v} for k, v in self.app.presets.items()],
                "path": self._preset_path()})
        if method == "PUT" and parts == ["targets"]:
            return self._send(200, self._save_presets(self._body()))
        if method == "POST" and parts == ["model-info"]:
            return self._send(200, self._model_info(self._body()))
        if method == "POST" and parts == ["suites"]:
            return self._send(201, self._create_suite(self._body()))
        if method == "PUT" and len(parts) == 2 and parts[0] == "suites":
            return self._send(200, self._save_suite(parts[1], self._body()))
        if method == "DELETE" and len(parts) == 2 and parts[0] == "suites":
            return self._send(200, self._delete_suite(parts[1]))
        if method == "PUT" and parts == ["config"]:
            return self._send(200, self._save_config(self._body()))
        if method == "GET" and parts == ["suites"]:
            return self._send(200, {"suites": self._suites()})
        if method == "GET" and len(parts) == 2 and parts[0] == "suites":
            suite = self._suite(parts[1])
            return self._send(200, suite) if suite else self._error(404, "not_found", "suite not found")
        if method == "GET" and parts == ["models"]:
            return self._send(200, self._models(q))
        if method == "POST" and parts == ["models"]:
            return self._send(200, self._models(self._body()))
        if method == "POST" and parts == ["plan"]:
            return self._send(200, self._build_plan(self._body()).public())
        if method == "POST" and parts == ["runs"]:
            return self._start_run(self._body())
        if method == "GET" and parts == ["active"]:
            return self._send(200, self.app.active_state())
        if method == "GET" and parts == ["queue"]:
            return self._send(200, runqueue.state())
        if method == "POST" and parts == ["queue", "add"]:
            return self._send(200, self.app.queue_add(self._body()))
        if method == "POST" and parts == ["queue", "remove"]:
            removed = runqueue.remove(str(self._body().get("id") or ""))
            return self._send(200, {"removed": removed, **runqueue.state()})
        if method == "POST" and parts == ["queue", "clear"]:
            return self._send(200, runqueue.clear())
        if method == "POST" and parts == ["queue", "start"]:
            res = self.app.queue_start()
            return self._send(202 if res.get("started") else 200, res)
        if method == "GET" and parts == ["jobs"]:
            return self._send(200, {"jobs": self.app.jobs.recent()})
        if method == "GET" and len(parts) == 2 and parts[0] == "jobs":
            job = self.app.jobs.get(parts[1])
            return self._send(200, job.public()) if job else self._error(404, "not_found", "job not found")
        if method == "GET" and len(parts) == 3 and parts[0] == "jobs" and parts[2] == "events":
            return self._events(parts[1])
        if method == "POST" and len(parts) == 3 and parts[0] == "jobs" and parts[2] == "cancel":
            job = self.app.jobs.get(parts[1])
            if job is not None and job.mode in ("bench", "llama-bench"):
                runqueue.arm(False)
            ok = self.app.jobs.cancel(parts[1])
            return self._send(200, {"cancelled": ok}) if ok else self._error(404, "not_found", "job not found")
        if method == "GET" and parts == ["runs"]:
            return self._send(200, self.app.history.list(
                root=q.get("root"), tag=q.get("tag"), model=q.get("model"),
                target=q.get("target"), suite=q.get("suite"), status=q.get("status"),
                q=q.get("q"), since=q.get("since"), until=q.get("until"),
                limit=int(q.get("limit") or 50), offset=int(q.get("offset") or 0),
                sort=q.get("sort") or "ts", order=q.get("order") or "desc"))
        if parts[:1] == ["roots"]:
            if method == "GET" and len(parts) == 1:
                return self._send(200, self._roots())
            if method == "GET" and len(parts) == 3 and parts[2] == "export":
                return self._export_root(parts[1])
        if parts[:1] == ["runs"]:
            return self._runs(method, parts, q)
        if method == "GET" and parts == ["summary"]:
            return self._send(200, self.app.history.summary(
                group_by=q.get("group_by") or "tag,model", metric=q.get("metric"),
                last=int(q["last"]) if q.get("last") else None,
                roots=[x for x in (q.get("roots") or "").split(",") if x] or None))
        if method == "POST" and parts == ["summary"]:
            body = self._body()
            result = self.app.history.summary(
                group_by=body.get("group_by") or "tag,model", metric=body.get("metric"),
                last=body.get("last"), roots=body.get("roots"))
            out = body.get("out") or "summary.md"
            path = self._safe_under(self.app.roots[0], out)
            with open(path, "w", encoding="utf-8") as f:
                f.write(result["markdown"])
            return self._send(200, {"path": path, "warnings": self._comparability(result)})
        if method == "GET" and parts == ["ab", "specs"]:
            return self._send(200, {"specs": self._ab_specs()})
        if method == "POST" and parts == ["ab", "plan"]:
            return self._send(200, self._ab_plan(self._body()))
        if method == "POST" and parts == ["ab", "build"]:
            from perfbench import abbuild
            return self._send(200, {"spec": abbuild.build_spec(self._body(), self.app.cfg)})
        if method == "GET" and parts == ["ab", "models"]:
            from perfbench import abbuild
            swap = abbuild.load_swap(self.app.cfg)
            names = sorted((swap.get("models") or {}).keys())
            return self._send(200, {"models": names})
        if method == "GET" and parts == ["ab", "defaults"]:
            from perfbench import abbuild
            model = self._query().get("model") or ""
            if not model:
                return self._error(400, "bad_request", "model is required")
            return self._send(200, {"defaults": abbuild.model_defaults(self.app.cfg, model)})
        if method == "POST" and parts == ["ab", "save"]:
            from perfbench import abbuild
            path = abbuild.save_spec(self._body(), HERE)
            return self._send(200, {"saved": path,
                                    "name": os.path.basename(path)})
        if method == "POST" and parts == ["ab", "runs"]:
            return self._start_ab(self._body())
        if method == "POST" and parts == ["hammer", "runs"]:
            return self._send(202, self._start_hammer(self._body()))
        if method == "GET" and parts == ["diagnostics"]:
            return self._send(200, {"errors": self.app.errors,
                                    "recovered": self.app.recovered,
                                    "roots": self._roots()})
        return self._error(404, "not_found", f"unknown endpoint {path}")

    # ---- editable artifacts ---------------------------------------------
    def _preset_path(self) -> str:
        """File that preset edits are written to (always targets.json)."""
        configured = self.app.cfg.get("presets")
        if configured:
            return os.path.abspath(str(configured))
        return os.path.join(HERE, "presets", "targets.json")

    def _save_presets(self, body: dict) -> dict:
        presets = body.get("presets")
        if not isinstance(presets, dict):
            raise ValueError("presets must be an object of name -> target")
        for name, value in presets.items():
            if not str(name).strip() or not isinstance(value, dict):
                raise ValueError(f"preset '{name}' must be a non-empty name and an object")
        path = self._preset_path()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        results.write_json_atomic(path, presets)
        self.app.presets = presets
        return {"saved": path, "presets": presets}

    def _suite_path(self, name: str) -> str:
        name = os.path.basename(str(name or "").strip())
        if name.endswith(".json"):
            name = name[:-len(".json")]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name or ""):
            raise ValueError("invalid suite name")
        return os.path.join(HERE, "tests", name + ".json")

    def _check_suite_data(self, data) -> dict:
        if not isinstance(data, dict) or not isinstance(data.get("cases"), dict):
            raise ValueError("suite must be an object with a 'cases' object")
        return data

    def _create_suite(self, body: dict) -> dict:
        path = self._suite_path(body.get("name", ""))
        data = self._check_suite_data(body.get("data"))
        if os.path.exists(path):
            raise ValueError(f"suite already exists: {os.path.basename(path)}")
        results.write_json_atomic(path, data)
        return {"saved": path, "suite": self._suite(os.path.basename(path)[:-5])}

    def _save_suite(self, name: str, body: dict) -> dict:
        path = self._suite_path(name)
        results.write_json_atomic(path, self._check_suite_data(body.get("data")))
        return {"saved": path, "suite": self._suite(os.path.basename(path)[:-5])}

    def _delete_suite(self, name: str) -> dict:
        from perfbench import options
        base = os.path.basename(str(name or "")).removesuffix(".json")
        if base in options.BUILTIN_TESTS:
            raise ValueError(f"'{base}' is a built-in suite and cannot be deleted")
        path = self._suite_path(base)
        if not os.path.isfile(path):
            raise FileNotFoundError("suite not found")
        os.unlink(path)
        return {"deleted": path}

    def _unmask(self, old, new):
        """Keep existing secrets when a redacted '***' value is saved back."""
        if new == "***" and old is not None:
            return old
        if isinstance(old, dict) and isinstance(new, dict):
            return {k: self._unmask(old.get(k), v) for k, v in new.items()}
        if isinstance(old, list) and isinstance(new, list):
            return [self._unmask(o, n) if isinstance(n, (dict, list)) else n
                    for o, n in zip(old, new)] if len(old) == len(new) else new
        return new

    def _save_config(self, body: dict) -> dict:
        values = body.get("values")
        if not isinstance(values, dict):
            raise ValueError("config values must be an object")
        values = self._unmask(self.app.cfg, values)
        path = self.app.config_path or os.path.join(HERE, "perf-bench.json")
        results.write_json_atomic(path, values)
        self.app.config_path = path
        self.app.cfg = config.load_config(path)
        self.app.presets = config.load_presets(self.app.cfg, HERE)
        return {"saved": path, "values": _redact(self.app.cfg)}

    # ---- data helpers ----------------------------------------------------
    def _health(self) -> dict:
        return {"status": "ok", "version": "0.2.0", "python": sys.version.split()[0],
                "assets": assets_hash(),
                "uptime_s": round(time.time() - self.app.started, 1),
                "active_jobs": len([j for j in self.app.jobs.jobs.values()
                                    if j.status in ("queued", "running")]),
                "history_roots": [{"path": p, "runs": len(history.list_run_files(p))}
                                  for p in self.app.roots],
                "recovered": self.app.recovered, "last_error": self.app.errors[-1] if self.app.errors else None}

    def _roots(self) -> dict:
        entries, warnings = self.app.history.scan()
        out = []
        for name, path in self.app.history.root_names().items():
            out.append({"name": name, "path": path,
                        "runs": len([e for e in entries if e["root"] == name or
                                     e["root"].startswith(name + "/")]),
                        "writable": os.access(path, os.W_OK),
                        "index": "ready"})
        return {"roots": out, "warnings": warnings}

    def _suites(self) -> list[dict]:
        out = []
        for name in options.BUILTIN_TESTS:
            suite = self._suite(name)
            if suite:
                out.append(suite)
        return out

    def _suite(self, name: str) -> dict | None:
        path = os.path.join(HERE, "tests", name + ".json")
        if not os.path.isfile(path):
            return None
        from perfbench import util
        data = util.read_structured(path) or {}
        return {"name": name, "path": path, "description": data.get("description", ""),
                "cases": data.get("cases", {})}

    def _models(self, body: dict) -> dict:
        body = dict(body or {})
        if body.get("api_key") and not self.app.allow_literal_key:
            raise ValueError("literal api_key is disabled; use api_key_env or "
                             "start the server with --allow-literal-key")
        base = body.get("base") or f"{body.get('scheme', 'http')}://{body.get('host', '127.0.0.1')}:{body.get('port', 8080)}"
        key = models.resolve_key(body.get("api_key_env", ""), body.get("api_key", ""))
        return {"target": base, **models.list_models(
            base, key, float(body.get("timeout", 15)), body.get("path_prefix", ""))}

    def _build_plan(self, body: dict):
        return self.app.build_plan(body)

    def _model_info(self, body: dict) -> dict:
        base = (body.get("base")
                or f"{body.get('scheme', 'http')}://{body.get('host', '127.0.0.1')}:{body.get('port', 8080)}")
        model = str(body.get("model") or "")
        if not model:
            raise ValueError("model is required")
        key = models.resolve_key(body.get("api_key_env", ""), body.get("api_key", ""))
        probe = engine.Probe(base, key, float(body.get("timeout", 15)),
                             body.get("path_prefix", ""), model,
                             config.llama_swap_dir(self.app.cfg))
        return {"model": model, "description": probe.describe_model()}

    def _start_run(self, body: dict):
        plan = self._build_plan(body)
        if body.get("dry_run"):
            return self._send(200, plan.public())
        job = self.app.jobs.start_bench(plan)
        return self._send(202, {"job_id": job.job_id, "run_id": job.run_id,
                                "mode": job.mode, "plan": plan.public(),
                                "events_url": f"/api/jobs/{job.job_id}/events"})

    def _runs(self, method: str, parts: list[str], q: dict):
        if method != "GET":
            return self._error(405, "method_not_allowed", "method not allowed")
        if len(parts) >= 3:
            tail = parts[1:]
            action = None
            if tail[-1] in ("rows", "export"):
                action = tail[-1]
                tail = tail[:-1]
            if len(tail) >= 2:
                root, run_id = "/".join(tail[:-1]), tail[-1]
                if action == "rows":
                    return self._rows(root, run_id, q)
                if action == "export":
                    return self._export_run(root, run_id, q)
            else:
                return self._error(404, "not_found", "not found")
        elif len(parts) == 2:
            root, run_id = q.get("root"), parts[1]
        else:
            return self._error(404, "not_found", "not found")
        if not root:
            return self._error(400, "invalid_request", "root is required")
        entry, doc = self.app.history.get(root, run_id)
        if not entry:
            return self._error(404, "not_found", "run not found")
        pivot = summary.pivot(doc.get("rows", []), group_by="variant")
        entry = dict(entry)
        entry["meta"] = doc.get("meta", {})
        entry["pivot"] = pivot["keys"]
        entry["rows_preview"] = doc.get("rows", [])[:50]
        return self._send(200, entry)

    def _rows(self, root: str, run_id: str, q: dict):
        _, doc = self.app.history.get(root, run_id)
        if not doc:
            return self._error(404, "not_found", "run not found")
        rows = doc.get("rows", [])
        offset = int(q.get("offset") or 0)
        limit = min(int(q.get("limit") or 500), 5000)
        return self._send(200, {"rows": rows[offset:offset + limit],
                                "total": len(rows), "offset": offset, "limit": limit})

    def _export_run(self, root: str, run_id: str, q: dict):
        entry, doc = self.app.history.get(root, run_id)
        if not doc:
            return self._error(404, "not_found", "run not found")
        fmt = q.get("format") or "json"
        if fmt == "csv":
            import csv
            import io
            buf = io.StringIO()
            w = csv.DictWriter(buf, fieldnames=results.FIELDS, extrasaction="ignore")
            w.writeheader()
            for row in doc.get("rows", []):
                w.writerow({k: row.get(k, "") for k in results.FIELDS})
            return self._send(200, buf.getvalue(), "text/csv", {
                "Content-Disposition": f'attachment; filename="run-{run_id}.csv"'})
        return self._send(200, doc, "application/json", {
            "Content-Disposition": f'attachment; filename="run-{run_id}.json"'})

    def _export_root(self, name: str):
        path = self.app.root_path(name)
        if not path:
            return self._error(404, "not_found", "root not found")
        import io
        import tarfile
        buf = io.BytesIO()
        with tarfile.open(fileobj=buf, mode="w:gz") as tar:
            tar.add(path, arcname=name)
        return self._send(200, buf.getvalue(), "application/gzip", {
            "Content-Disposition": f'attachment; filename="{name.replace("/", "-")}.tar.gz"'})

    def _safe_under(self, root: str, rel: str) -> str:
        path = os.path.realpath(os.path.join(root, rel))
        root = os.path.realpath(root)
        if not (path == root or path.startswith(root + os.sep)):
            raise ValueError("path escapes the results root")
        return path

    def _comparability(self, result: dict) -> list[dict]:
        warnings = []
        for key in result.get("keys", []):
            for cell in key.get("cells", []):
                if cell.get("low_confidence"):
                    warnings.append({"kind": "spread", "test": key["test"],
                                     "phase": key["phase"], "depth": key["depth"],
                                     "metric": key["metric"],
                                     "message": "spread above 10%"})
        return warnings

    def _events(self, job_id: str):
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
                    self.wfile.write(f"id: {last}\nevent: {ev['type']}\ndata: {data}\n\n".encode())
                self.wfile.flush()
                if job.status in TERMINAL and not events:
                    break
                if job.status in TERMINAL:
                    # drain one final batch
                    events = job.events_since(last, timeout=0)
                    for ev in events:
                        last = ev["seq"]
                        data = json.dumps(ev, default=_json_default)
                        self.wfile.write(f"id: {last}\nevent: {ev['type']}\ndata: {data}\n\n".encode())
                    self.wfile.flush()
                    break
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            with self.app.lock:
                self.app.sse_clients -= 1

    def _ab_specs(self) -> list[dict]:
        out = []
        for path in sorted(glob.glob(os.path.join(HERE, "ab*.json")) +
                           glob.glob(os.path.join(HERE, "specs", "*.json"))):
            try:
                from perfbench import util
                data = util.read_structured(path) or {}
                out.append({"name": os.path.basename(path), "path": path,
                            "mode": "probe" if data.get("interference") else "ab",
                            "arms": len(data.get("arms", []))})
            except Exception:
                continue
        return out

    def _spec_path(self, name: str) -> str | None:
        for item in self._ab_specs():
            if item["name"] == name or item["path"] == name:
                return item["path"]
        return None

    def _ab_plan(self, body: dict) -> dict:
        name = str(body.get("spec") or "")
        path = self._spec_path(name)
        if not path:
            raise ValueError(f"spec is not whitelisted: {name}")
        return {"spec": path, "mode": body.get("mode", "ab"),
                "warning": "this spec contains shell templates executed on the host"}

    def _start_ab(self, body: dict) -> None:
        self.app.jobs._assert_idle()
        spec = self._ab_plan(body)
        mode = body.get("mode") or "ab"
        cmd = [sys.executable, os.path.join(HERE, "ab.py"), mode,
               "--spec", spec["spec"], "--reps", str(body.get("reps", 3)),
               "--rounds", str(body.get("rounds", 2)), "--gen", str(body.get("gen", 1024)),
               "--prompt-tokens", str(body.get("prompt_tokens", 8000)),
               "--timeout", str(body.get("timeout", 1800))]
        if body.get("port"):
            cmd += ["--port", str(body["port"])]
        if body.get("ready_timeout"):
            cmd += ["--ready-timeout", str(body["ready_timeout"])]
        if body.get("out"):
            cmd += ["--out", str(body["out"])]
        if body.get("tag"):
            cmd += ["--tag", str(body["tag"])]
        bench_lock = locking.acquire(
            os.path.join(self.app.roots[0], locking.BENCH_LOCK),
            locking.benchmark_owner("web-ab", "pending"))
        job = Job("j-" + secrets.token_hex(6), "ab-" + secrets.token_hex(4), mode, _CommandPlan(cmd, HERE), 2000)
        self.app.jobs.jobs[job.job_id] = job

        def work():
            job.status = "running"
            job.started_at = time.strftime("%Y-%m-%dT%H:%M:%S")
            job.emit("status", {"status": "running"})
            proc = None
            try:
                proc = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.PIPE,
                                        stderr=subprocess.STDOUT, text=True,
                                        start_new_session=True)
                for line in proc.stdout:
                    if line.startswith("PB_ROW "):
                        try:
                            data = json.loads(line[7:])
                        except ValueError:
                            data = None
                        if data:
                            job.emit("progress", data)
                            job.emit("row", {"row": data})
                            continue
                    job.emit("log", {"message": line.rstrip()})
                    if job.cancel_event.is_set():
                        proc.terminate()
                        break
                proc.wait(timeout=30)
            except Exception as exc:
                job.emit("log", {"message": f"error: {type(exc).__name__}: {exc}"})
                if proc is not None:
                    try:
                        proc.kill()
                    except Exception:
                        pass
            finally:
                bench_lock.release()
            returncode = proc.returncode if proc is not None else -1
            job.status = "cancelled" if job.cancel_event.is_set() else (
                "completed" if returncode == 0 else "failed")
            job.result = {"returncode": returncode}
            job.finished_at = time.strftime("%Y-%m-%dT%H:%M:%S")
            job.emit("done", {"status": job.status, **job.result})

        job.thread = threading.Thread(target=work, daemon=True)
        job.thread.start()
        self._send(202, {"job_id": job.job_id, "run_id": job.run_id,
                         "mode": mode, "spec": spec,
                         "events_url": f"/api/jobs/{job.job_id}/events"})

    def _start_hammer(self, body: dict) -> dict:
        return self.app.jobs.start_hammer(body).public()

    # ---- static ----------------------------------------------------------
    def _static(self, path: str):
        if path in ("", "/"):
            path = "/index.html"
        rel = path.lstrip("/")
        target = os.path.realpath(os.path.join(STATIC, rel))
        if not (target == STATIC or target.startswith(STATIC + os.sep)) or not os.path.isfile(target):
            return self._error(404, "not_found", "not found")
        ctype = mimetypes.guess_type(target)[0] or "application/octet-stream"
        with open(target, "rb") as f:
            body = f.read()
        if os.path.basename(target) == "index.html":
            body = body.replace(b"__PB_TOKEN__", self.app.token.encode())
            body = body.replace(b"__PB_ASSETS__", assets_hash().encode())
        self._send(200, body, ctype, {
            "Cache-Control": "no-store",
            "Content-Security-Policy": "default-src 'self'; img-src 'self' data:; "
                                       "style-src 'self' 'unsafe-inline'; script-src 'self'; "
                                       "connect-src 'self'"})
