"""Background jobs: one subprocess at a time, log streamed over SSE."""
import collections
import datetime as dt
import json
import os
import re
import signal
import socket
import subprocess
import threading
import time

from webapp import store

BENCH_LOCK = ".quality-bench.lock"
BENCH_RE = re.compile(r"=== \[(\d+)/(\d+)\] bench=([a-z0-9_]+)")


def _now():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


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
    def __init__(self, job_id, run_name, mode, command, env, cwd=store.HERE):
        self.job_id = job_id
        self.run_name = run_name
        self.mode = mode
        self.command = command
        self.env = env
        self.cwd = cwd
        self.status = "queued"
        self.created_at = _now()
        self.started_at = None
        self.finished_at = None
        self.result = None
        self.error = None
        self.returncode = None
        self.progress = {"bench": "", "index": 0, "total": 0}
        self.questions = {"overall": {"answered": 0, "total": 0, "percent": 0.0},
                          "current": None, "index": 0, "of": 0}
        self.bench_keys = None
        self.cancel_event = threading.Event()
        self.events = collections.deque(maxlen=4000)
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

    def public(self):
        return {"job_id": self.job_id, "run_name": self.run_name,
                "mode": self.mode, "status": self.status,
                "command": self.command, "progress": self.progress,
                "questions": self.questions,
                "created_at": self.created_at, "started_at": self.started_at,
                "finished_at": self.finished_at, "returncode": self.returncode,
                "result": self.result, "error": self.error}


class JobManager:
    def __init__(self, max_events=4000, poll_interval=2.0):
        self.jobs = {}
        self.active = None
        self.lock = threading.Lock()
        self.poll_interval = poll_interval

    def start(self, mode, run_name, command, env, cwd=store.HERE,
              lock=False, on_done=None, benches=None):
        bench_keys = None
        if mode == "run":
            bench_keys = [k for k in (benches or store.BENCH_KEYS)
                          if k in store.BENCH_KEYS]
        with self.lock:
            if self.active:
                job = self.jobs.get(self.active)
                raise JobBusy({"client": "web", "run_name": job.run_name,
                               "pid": os.getpid(), "host": socket.gethostname()})
            job = Job("j-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S")
                      + "-" + os.urandom(2).hex(), run_name, mode, command, env, cwd)
            self.jobs[job.job_id] = job
            self.active = job.job_id
            if lock:
                job.lock_path = lock_path()
                acquire_lock(run_name, "web")
            job.bench_keys = bench_keys
            if bench_keys is not None:
                job.questions = self._questions_payload(job)

        def work():
            job.status = "running"
            job.started_at = _now()
            job.emit("status", {"status": "running", "run_name": job.run_name,
                                "mode": mode})
            job.emit("log", {"message": "$ " + " ".join(command)})
            if bench_keys is not None:
                job.emit("questions", job.questions)
                threading.Thread(target=self._monitor_questions,
                                 args=(job, bench_keys), daemon=True,
                                 name=f"questions-{job.job_id}").start()
            try:
                self._execute(job)
            except Exception as exc:
                job.status = "failed"
                job.error = {"code": "job_failed",
                             "message": f"{type(exc).__name__}: {exc}"}
                job.emit("error", job.error)
            finally:
                if bench_keys is not None:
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
                job.emit("done", {"status": job.status,
                                  "run_name": job.run_name,
                                  "returncode": job.returncode,
                                  "result": job.result, "error": job.error})

        job.thread = threading.Thread(target=work, daemon=True,
                                     name=f"{mode}-{job.job_id}")
        job.thread.start()
        return job

    def _execute(self, job):
        proc = subprocess.Popen(job.command, cwd=job.cwd, env=job.env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, bufsize=1, start_new_session=True)
        job.proc = proc
        for line in proc.stdout:
            job.emit("log", {"message": line.rstrip()})
            self._track(job, line)
            if job.cancel_event.is_set():
                self._terminate(proc)
                break
        proc.wait(timeout=30)
        job.returncode = proc.returncode
        if job.cancel_event.is_set():
            job.status = "cancelled"
        else:
            job.status = "completed" if proc.returncode == 0 else "failed"
            if job.status == "failed":
                job.error = {"code": "exit_code",
                             "message": f"exit code {proc.returncode}",
                             "details": {"command": job.command}}

    def _questions_payload(self, job):
        return store.progress_snapshot(job.run_name, job.bench_keys, active=True)

    def _monitor_questions(self, job, bench_keys):
        # containers write answers files; poll them so the bars move mid-bench
        while job.status in ("queued", "running") and not job.cancel_event.is_set():
            payload = self._questions_payload(job)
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

    def cancel(self, job_id):
        job = self.jobs.get(job_id)
        if not job:
            return False
        job.cancel_event.set()
        return True

    def recent(self):
        return [job.public() for job in sorted(
            self.jobs.values(), key=lambda j: j.created_at, reverse=True)]