"""Background jobs: one subprocess at a time, log streamed over SSE.

A job may carry several steps (a queue of model runs): they execute one after
another inside the same job, each followed by score.py, so the live panel shows
one continuous session across the whole queue."""
import collections
import datetime as dt
import json
import os
import queue as queue_mod
import re
import signal
import socket
import subprocess
import sys
import threading
import time

from webapp import store

BENCH_LOCK = ".quality-bench.lock"
BENCH_RE = re.compile(r"=== \[(\d+)/(\d+)\] bench=([a-z0-9_]+)")


def _now():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def python_bin():
    """The bench venv when it exists, else the interpreter running the server."""
    venv = os.path.join(store.HERE, ".benchenv", "bin", "python")
    return venv if os.path.exists(venv) else sys.executable


class JobBusy(RuntimeError):
    def __init__(self, owner):
        self.owner = owner or {}
        who = owner.get("run_name") or owner.get("pid") or "another client"
        super().__init__(f"{owner.get('client', 'client')} {who} "
                         f"on {owner.get('host', 'unknown host')}")


def lock_path():
    """Shared run lock; QUALITY_BENCH_LOCK overrides the location (tests)."""
    return os.environ.get("QUALITY_BENCH_LOCK") or os.path.join(store.HERE, BENCH_LOCK)


def acquire_lock(run_name="", client="web"):
    """One run at a time; a stale lock (dead pid) is taken over."""
    path = lock_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    owner = {"client": client, "run_name": run_name,
             "pid": os.getpid(), "host": socket.gethostname(),
             "started": _now()}
    for _ in range(2):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
        except FileExistsError:
            saved = _read_owner(path)
            pid = int(saved.get("pid") or 0)
            stale = pid and saved.get("host") == socket.gethostname() \
                and not _alive(pid)
            if time.time() - os.path.getmtime(path) > 6 * 3600 or stale:
                os.unlink(path)
                continue
            raise JobBusy(saved)
        else:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(owner, f)
            return owner
    raise JobBusy(_read_owner(path))


def _read_owner(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def release_lock(path):
    try:
        os.unlink(path)
    except OSError:
        pass


class Job:
    def __init__(self, job_id, steps, mode, kind="raw", max_events=4000,
                 step_hook=None, auto_score=False):
        self.job_id = job_id
        self.steps = steps
        first = steps[0]
        self.run_name = first["run_name"]
        self.mode = mode
        self.kind = kind
        self.command = first["command"]
        self.env = first["env"]
        self.cwd = first.get("cwd") or store.HERE
        self.status = "queued"
        self.created_at = _now()
        self.started_at = None
        self.finished_at = None
        self.result = None
        self.error = None
        self.returncode = None
        self.step_index = 0
        self.step_results = []
        self.step_hook = step_hook
        self.auto_score = auto_score
        self.progress = {"bench": "", "index": 0, "total": 0}
        self.questions = {"overall": {"answered": 0, "total": 0, "percent": 0.0},
                          "current": None, "index": 0, "of": 0}
        self.bench_keys = first.get("benches")
        self.cancel_event = threading.Event()
        self.events = collections.deque(maxlen=max_events)
        self.seq = 0
        self.cond = threading.Condition()
        self.proc = None
        self.lock_path = None

    def emit(self, kind, payload=None):
        with self.cond:
            self.seq += 1
            event = {"seq": self.seq, "type": kind, "ts": _now()}
            event.update(payload or {})
            self.events.append(event)
            self.cond.notify_all()

    def events_since(self, seq, timeout=15):
        with self.cond:
            if self.seq <= seq and self.status in ("queued", "running"):
                self.cond.wait(timeout)
            return [e for e in self.events if e["seq"] > seq]

    def queue_public(self):
        return {"total": len(self.steps),
                "index": max(1, self.step_index),
                "done": [r["run_name"] for r in self.step_results],
                "pending": [s["run_name"] for s in self.steps[self.step_index:]]}

    def public(self):
        return {"job_id": self.job_id, "run_name": self.run_name,
                "mode": self.mode, "status": self.status,
                "command": self.command, "progress": self.progress,
                "questions": self.questions,
                "queue": self.queue_public(),
                "created_at": self.created_at, "started_at": self.started_at,
                "finished_at": self.finished_at, "returncode": self.returncode,
                "result": self.result, "error": self.error}


class JobManager:
    def __init__(self, max_events=4000, poll_interval=2.0):
        self.jobs = {}
        self.active = None
        self.lock = threading.Lock()
        self.poll_interval = poll_interval
        self.max_events = max_events

    def _new_id(self):
        return "j-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + os.urandom(2).hex()

    def start(self, mode, run_name, command, env, cwd=store.HERE,
              lock=False, on_done=None, benches=None):
        step = {"run_name": run_name, "command": command, "env": env,
                "cwd": cwd, "benches": benches}
        return self.start_steps([step], mode=mode, kind="run" if mode == "run" else "raw",
                                lock=lock, on_done=on_done)

    def start_steps(self, steps, mode="run", kind="raw", lock=False, on_done=None,
                    step_hook=None, auto_score=False):
        with self.lock:
            if self.active:
                job = self.jobs.get(self.active)
                raise JobBusy({"client": "web", "run_name": job.run_name,
                               "pid": os.getpid(), "host": socket.gethostname()})
            job = Job(self._new_id(), steps, mode, kind=kind, max_events=self.max_events,
                      step_hook=step_hook, auto_score=auto_score)
            self.jobs[job.job_id] = job
            self.active = job.job_id
            if lock:
                job.lock_path = lock_path()
                acquire_lock(job.run_name, "web")
            if kind == "run":
                job.questions = self._questions_payload(job)

        def work():
            job.status = "running"
            job.started_at = _now()
            job.emit("status", {"status": "running", "run_name": job.run_name,
                                "mode": mode, "queue": job.queue_public()})
            if kind == "run":
                job.emit("questions", job.questions)
                threading.Thread(target=self._monitor_questions, args=(job,),
                                 daemon=True, name=f"questions-{job.job_id}").start()
            try:
                for idx, step in enumerate(job.steps):
                    if job.cancel_event.is_set():
                        break
                    job.step_index = idx + 1
                    job.run_name = step["run_name"]
                    job.command = step["command"]
                    job.env = step["env"]
                    job.cwd = step.get("cwd") or store.HERE
                    job.bench_keys = step.get("benches")
                    job.progress = {"bench": "", "index": 0, "total": 0}
                    job.emit("step", {"run_name": job.run_name, "index": job.step_index,
                                      "total": len(job.steps),
                                      "queue": job.queue_public()})
                    self._hook(job, "start", step)
                    job.emit("log", {"message": "$ " + " ".join(job.command)})
                    if kind == "run":
                        job.questions = self._questions_payload(job)
                        job.emit("questions", job.questions)
                    rc = self._execute(job)
                    job.returncode = rc
                    job.step_results.append({"run_name": job.run_name, "returncode": rc})
                    if kind == "run" and not job.cancel_event.is_set() \
                            and (len(job.steps) > 1 or job.auto_score) and rc == 0:
                        self._auto_score(job)
                    overall = None
                    if kind == "run":
                        results = store.read_results(job.run_name)
                        overall = (results.get("overall") or {}).get("acc")
                    self._hook(job, "done", step, returncode=rc, overall_acc=overall)
                    if job.cancel_event.is_set():
                        break
                if job.cancel_event.is_set():
                    job.status = "cancelled"
                else:
                    failed = [r for r in job.step_results if r["returncode"] != 0]
                    if len(job.step_results) == len(job.steps) and not failed:
                        job.status = "completed"
                    else:
                        job.status = "failed"
                        job.error = {"code": "exit_code",
                                     "message": "exit code " + ", ".join(
                                         f"{r['run_name']}={r['returncode']}" for r in failed) or "unknown",
                                     "details": {"failed": [r["run_name"] for r in failed]}}
            except Exception as exc:
                job.status = "failed"
                job.error = {"code": "job_failed",
                             "message": f"{type(exc).__name__}: {exc}"}
                job.emit("error", job.error)
            finally:
                if kind == "run":
                    payload = self._questions_payload(job)
                    if payload != job.questions:
                        job.questions = payload
                        job.emit("questions", payload)
                job.finished_at = _now()
                if job.lock_path:
                    release_lock(job.lock_path)
                with self.lock:
                    if self.active == job.job_id:
                        self.active = None
                if on_done:
                    on_done(job)
                if len(job.steps) > 1:
                    job.result = {"runs": job.step_results}
                job.emit("done", {"status": job.status,
                                  "run_name": job.run_name,
                                  "returncode": job.returncode,
                                  "result": job.result, "error": job.error,
                                  "queue": job.queue_public()})

        job.thread = threading.Thread(target=work, daemon=True,
                                      name=f"{mode}-{job.job_id}")
        job.thread.start()
        return job

    def _hook(self, job, phase, step, **info):
        if job.step_hook is None:
            return
        try:
            job.step_hook(phase, step, **info)
        except Exception as exc:      # a hook must never kill the job
            job.emit("log", {"message": f"!! hook failed: {type(exc).__name__}: {exc}"})

    def _execute(self, job):
        proc = subprocess.Popen(job.command, cwd=job.cwd, env=job.env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, bufsize=1, start_new_session=True)
        job.proc = proc
        lines = queue_mod.Queue()

        def reader():
            try:
                for line in proc.stdout:
                    lines.put(line)
            except (OSError, ValueError):
                pass
            finally:
                lines.put(None)

        reader_thread = threading.Thread(target=reader, daemon=True)
        reader_thread.start()
        # poll for cancel between lines: a quiet command must not block cancelling
        while True:
            if job.cancel_event.is_set():
                self._terminate(proc)
                break
            try:
                line = lines.get(timeout=0.2)
            except queue_mod.Empty:
                if proc.poll() is not None and lines.empty():
                    break
                continue
            if line is None:
                break
            job.emit("log", {"message": line.rstrip()})
            self._track(job, line)
        try:
            proc.wait(timeout=30)
        except subprocess.TimeoutExpired:
            self._terminate(proc)
            proc.wait()
        reader_thread.join(timeout=2)
        while True:
            try:
                line = lines.get_nowait()
            except queue_mod.Empty:
                break
            if line is None:
                continue
            job.emit("log", {"message": line.rstrip()})
            self._track(job, line)
        job.proc = None
        return proc.returncode

    def _auto_score(self, job):
        """Score the run that just finished; its output joins the job log and run.log."""
        run_name = job.run_name
        cmd = [python_bin(), os.path.join(store.HERE, "score.py"), run_name]
        job.emit("log", {"message": "$ " + " ".join(cmd)})
        log_file = None
        try:
            log_file = open(os.path.join(store.RUNS, run_name, "run.log"), "a",
                            encoding="utf-8")
        except OSError:
            log_file = None
        proc = subprocess.Popen(cmd, cwd=store.HERE, env=job.env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, bufsize=1, start_new_session=True)
        job.proc = proc
        try:
            for line in proc.stdout:
                job.emit("log", {"message": line.rstrip()})
                if log_file is not None:
                    log_file.write(line.rstrip() + "\n")
                    log_file.flush()
                if job.cancel_event.is_set():
                    self._terminate(proc)
                    break
            try:
                proc.wait(timeout=60)
            except subprocess.TimeoutExpired:
                self._terminate(proc)
        finally:
            if log_file is not None:
                log_file.close()
            job.proc = None

    def _questions_payload(self, job):
        return store.progress_snapshot(job.run_name, job.bench_keys, active=True)

    def _monitor_questions(self, job):
        # containers write answers files; poll them so the bars move mid-bench
        while job.status in ("queued", "running") and not job.cancel_event.is_set():
            try:
                payload = self._questions_payload(job)
            except OSError:
                payload = job.questions
            if payload != job.questions:
                job.questions = payload
                job.emit("questions", payload)
            time.sleep(self.poll_interval)

    def active_job(self):
        return self.jobs.get(self.active) if self.active else None

    def _track(self, job, line):
        """Bench progress from the run.sh log lines."""
        match = BENCH_RE.search(line)
        if not match:
            return
        index, total, bench = match.groups()
        job.progress = {"bench": bench, "index": int(index), "total": int(total)}
        job.emit("progress", {"bench": bench, "index": int(index),
                              "total": int(total),
                              "label": store.BENCH_LABEL.get(bench, bench),
                              "run_name": job.run_name})

    def _terminate(self, proc):
        try:
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        except (OSError, ProcessLookupError):
            proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            except (OSError, ProcessLookupError):
                proc.kill()

    def get(self, job_id):
        return self.jobs.get(job_id)

    def reorder_steps(self, order_ids):
        """Reorder pending steps of the active run job to match queue order."""
        job = self.active_job()
        if job is None or job.kind != "run" or not order_ids:
            return False
        idx = max(0, min(job.step_index, len(job.steps)))
        pending = job.steps[idx:]
        by_id = {s.get("item_id"): s for s in pending if s.get("item_id")}
        new_pending = []
        used = set()
        for item_id in order_ids:
            if item_id in by_id and item_id not in used:
                new_pending.append(by_id[item_id])
                used.add(item_id)
        for step in pending:
            if step.get("item_id") not in used:
                new_pending.append(step)
        job.steps[:] = job.steps[:idx] + new_pending
        return True

    def cancel(self, job_id):
        job = self.jobs.get(job_id)
        if not job or job.status not in ("queued", "running"):
            return False
        job.cancel_event.set()
        return True

    def recent(self):
        return [job.public() for job in sorted(
            self.jobs.values(), key=lambda j: j.created_at, reverse=True)]
