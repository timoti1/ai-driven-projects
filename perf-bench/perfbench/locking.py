"""Cross-process benchmark and writer locks stored next to the results."""
from __future__ import annotations

import json
import os
import socket
import time
from contextlib import contextmanager

BENCH_LOCK = ".perf-bench.lock"
WRITE_LOCK = ".perf-bench.write.lock"


class BenchmarkBusy(RuntimeError):
    def __init__(self, owner: dict):
        self.owner = owner or {}
        who = owner.get("run_id") or owner.get("pid") or "another process"
        super().__init__(f"benchmark_busy: {owner.get('client', 'client')} {who} "
                         f"on {owner.get('host', 'unknown host')}")


def _pid_alive(pid: int) -> bool:
    if not pid:
        return False
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


def _try_create(path: str, owner: dict) -> bool:
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError:
        return False
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(owner, f)
        f.flush()
        os.fsync(f.fileno())
    return True


def _read_owner(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _stale(path: str, stale_after: float) -> bool:
    owner = _read_owner(path)
    pid = int(owner.get("pid") or 0)
    same_host = owner.get("host") in (None, "", socket.gethostname())
    age = time.time() - os.path.getmtime(path)
    if same_host and pid and not _pid_alive(pid):
        return True
    return age > stale_after


class Lock:
    def __init__(self, path: str):
        self.path = path

    def release(self) -> None:
        try:
            os.unlink(self.path)
        except FileNotFoundError:
            pass


def acquire(path: str, owner: dict, stale_after: float = 86400,
            timeout: float = 0) -> Lock:
    owner = {**owner, "pid": os.getpid(), "host": socket.gethostname(),
             "started": time.time()}
    deadline = time.time() + timeout
    while True:
        if _try_create(path, owner):
            return Lock(path)
        if _stale(path, stale_after):
            try:
                os.unlink(path)
            except FileNotFoundError:
                pass
            continue
        if time.time() >= deadline:
            raise BenchmarkBusy(_read_owner(path))
        time.sleep(0.05)


def benchmark_owner(client: str, run_id: str = "") -> dict:
    return {"client": client, "run_id": run_id}


@contextmanager
def benchmark_lock(out_dir: str, owner: dict, stale_after: float = 86400):
    os.makedirs(out_dir, exist_ok=True)
    lock = acquire(os.path.join(out_dir, BENCH_LOCK), owner, stale_after)
    try:
        yield lock
    finally:
        lock.release()


@contextmanager
def writer_lock(out_dir: str, timeout: float = 30):
    os.makedirs(out_dir, exist_ok=True)
    lock = acquire(os.path.join(out_dir, WRITE_LOCK),
                   {"client": "writer"}, stale_after=300, timeout=timeout)
    try:
        yield lock
    finally:
        lock.release()


def current_benchmark_owner(out_dir: str) -> dict | None:
    path = os.path.join(out_dir, BENCH_LOCK)
    if not os.path.exists(path):
        return None
    if _stale(path, 86400):
        return None
    return _read_owner(path)
