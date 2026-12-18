"""In-memory job lifecycle for the web and TUI clients."""
from __future__ import annotations

import collections
import datetime as dt
import json
import os
import threading
import time
import urllib.request
import uuid

from perfbench import journal as journal_mod, loadgen, locking, results, runner
from perfbench.reporting import Reporter


def _now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


class Job:
    def __init__(self, job_id: str, run_id: str, mode: str, plan, max_events: int = 2000):
        self.job_id = job_id
        self.run_id = run_id
        self.mode = mode
        self.plan = plan
        self.status = "queued"
        self.created_at = _now()
        self.started_at = None
        self.finished_at = None
        self.result = None
        self.error = None
        self.rows = []
        self.progress = {"cases_done": 0, "rows": 0}
        self.cancel_event = threading.Event()
        self.events = collections.deque(maxlen=max_events)
        self.seq = 0
        self.cond = threading.Condition()
        self.thread = None

    def emit(self, kind: str, payload: dict | None = None) -> None:
        with self.cond:
            self.seq += 1
            event = {"seq": self.seq, "type": kind}
            event.update(payload or {})
            self.events.append(event)
            self.cond.notify_all()

    def events_since(self, seq: int, timeout: float = 15) -> list[dict]:
        with self.cond:
            if self.seq <= seq and self.status in ("queued", "running"):
                self.cond.wait(timeout)
            return [e for e in self.events if e["seq"] > seq]

    def public(self) -> dict:
        return {
            "job_id": self.job_id,
            "run_id": self.run_id,
            "status": self.status,
            "mode": self.mode,
            "created_at": self.created_at,
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "progress": self.progress,
            "journal": os.path.join(self.plan.out_dir, f".job-{self.run_id}.jsonl"),
            "plan": self.plan.public(),
            "result": self.result,
            "error": self.error,
            "rows": len(self.rows),
        }

    def last_event_id(self) -> int:
        return self.seq


class _JobReporter(Reporter):
    def __init__(self, job: Job):
        self.job = job

    def log(self, message: str) -> None:
        self.job.emit("log", {"ts": _now(), "level": "info", "message": message})

    def row(self, row: dict) -> None:
        self.job.rows.append(row)
        self.job.emit("row", {"row": row})

    def progress(self, **counters) -> None:
        self.job.progress.update(counters)
        self.job.emit("progress", counters)

    def status(self, status: str, **extra) -> None:
        self.job.emit("status", {"status": status, **extra})


class JobManager:
    def __init__(self, results_root: str, client: str = "web",
                 max_events: int = 2000):
        self.results_root = results_root
        self.client = client
        self.max_events = max_events
        self.jobs: dict[str, Job] = {}
        self.lock = threading.Lock()
        self.active_benchmark: str | None = None

    def _new_id(self) -> str:
        return "j-" + dt.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:4]

    def _assert_idle(self) -> None:
        owner = locking.current_benchmark_owner(self.results_root)
        if owner:
            raise locking.BenchmarkBusy(owner)
        with self.lock:
            if self.active_benchmark:
                job = self.jobs.get(self.active_benchmark)
                raise locking.BenchmarkBusy(
                    {"client": "web", "run_id": job.run_id if job else "",
                     "host": "local"})

    def _assert_active_free(self) -> None:
        """One load generator at a time; benchmark runs may coexist with it."""
        with self.lock:
            if self.active_benchmark:
                job = self.jobs.get(self.active_benchmark)
                if job and job.mode == "hammer":
                    raise locking.BenchmarkBusy(
                        {"client": "web", "run_id": job.run_id, "host": "local"})

    def start_bench(self, plan, run_id: str | None = None,
                    on_start=None, on_done=None) -> Job:
        self._assert_idle()
        run_id = run_id or runner.results.new_run_id(plan.out_dir)
        job = Job(self._new_id(), run_id, plan.mode, plan, self.max_events)
        with self.lock:
            self.jobs[job.job_id] = job
            self.active_benchmark = job.job_id

        def work():
            job.status = "running"
            job.started_at = _now()
            job.emit("status", {"status": "running", "run_id": job.run_id})
            try:
                result = runner.execute(plan, _JobReporter(job),
                                        cancel_event=job.cancel_event,
                                        client=self.client, run_id=job.run_id)
                job.rows = result["rows"]
                job.result = {k: result[k] for k in
                              ("run_id", "status", "json", "csv")}
                job.status = result["status"]
                job.emit("done", {"status": job.status, **job.result,
                                  "rows": len(job.rows)})
            except locking.BenchmarkBusy as exc:
                job.status = "failed"
                job.error = {"code": "benchmark_busy", "message": str(exc),
                             "details": exc.owner}
                job.emit("error", job.error)
            except Exception as exc:
                job.status = "failed"
                job.error = {"code": "run_failed",
                             "message": f"{type(exc).__name__}: {exc}"}
                job.emit("error", job.error)
            finally:
                job.finished_at = _now()
                with self.lock:
                    if self.active_benchmark == job.job_id:
                        self.active_benchmark = None
                if on_done is not None:
                    try:
                        on_done(job)
                    except Exception:
                        pass

        if on_start is not None:
            try:
                on_start(job)
            except Exception:
                pass
        job.thread = threading.Thread(target=work, daemon=True,
                                      name=f"bench-{job.job_id}")
        job.thread.start()
        return job

    def start_hammer(self, params: dict) -> Job:
        self._assert_active_free()
        job = Job(self._new_id(), "hammer-" + uuid.uuid4().hex[:8], "hammer",
                  _HammerPlan(params), self.max_events)
        with self.lock:
            self.jobs[job.job_id] = job
            self.active_benchmark = job.job_id

        def work():
            job.status = "running"
            job.started_at = _now()
            job.emit("status", {"status": "running"})
            try:
                result = loadgen.run_load(
                    params,
                    emit_log=lambda m: job.emit("log", {"message": m}),
                    emit_text=lambda t: job.emit("text", {"text": t}),
                    emit_row=lambda r: (job.rows.append(r),
                                        job.emit("row", {"row": r})),
                    on_progress=lambda p: (job.progress.update(p),
                                           job.emit("progress", job.progress)),
                    cancel_event=job.cancel_event)
                url = result.pop("url")
                run_id = results.new_run_id(self.results_root)
                results.save(result["rows"], self.results_root,
                             params.get("tag") or "load", run_id,
                             meta={"client": "web", "mode": "load",
                                   "target": params.get("host", ""),
                                   "model": params.get("model", "")},
                             status="cancelled" if job.cancel_event.is_set()
                             else "completed")
                job.status = ("cancelled" if job.cancel_event.is_set()
                              else "completed")
                job.result = {"ok": result["ok"], "errors": result["errors"],
                              "url": url, "run_id": run_id}
                job.emit("done", {"status": job.status, **job.result})
            except Exception as exc:
                job.status = "failed"
                job.error = {"code": "load_failed",
                             "message": f"{type(exc).__name__}: {exc}"}
                job.emit("error", job.error)
            finally:
                with self.lock:
                    if self.active_benchmark == job.job_id:
                        self.active_benchmark = None

        job.thread = threading.Thread(target=work, daemon=True)
        job.thread.start()
        return job

    def get(self, job_id: str) -> Job | None:
        return self.jobs.get(job_id)

    def cancel(self, job_id: str) -> bool:
        job = self.jobs.get(job_id)
        if not job:
            return False
        job.cancel_event.set()
        return True

    def recent(self) -> list[dict]:
        return [j.public() for j in sorted(self.jobs.values(),
                                           key=lambda x: x.created_at, reverse=True)]

    def recover(self) -> list[str]:
        recovered = journal_mod.recover(self.results_root)
        for run_id in recovered:
            job = Job(self._new_id(), run_id, "bench", _EmptyPlan(self.results_root),
                      self.max_events)
            job.status = job.result = None
            job.status = "partial"
            job.created_at = job.started_at = job.finished_at = _now()
            job.result = {"run_id": run_id, "status": "partial"}
            job.emit("done", {"status": "partial", "run_id": run_id})
            self.jobs[job.job_id] = job
        return recovered


class _EmptyPlan:
    def __init__(self, out_dir):
        self.out_dir = out_dir

    def public(self):
        return {"recovered": True}

    def out(self):
        return self.out_dir


class _HammerPlan:
    def __init__(self, params: dict):
        self.params = params
        self.out_dir = params.get("out") or "results"

    def public(self) -> dict:
        return {k: v for k, v in self.params.items() if k != "api_key"}
