"""Atomic run-result persistence and the shared CSV export."""
from __future__ import annotations

import csv
import datetime as dt
import glob
import json
import os
import tempfile

from perfbench import locking

FIELDS = ["ts", "tag", "run_id", "target", "model", "test", "phase", "depth",
          "metric", "value", "first_token_s", "detail", "gpu_delta_mb",
          "repeat", "variant", "engine", "started_at", "finished_at"]

SCHEMA_VERSION = 2


def new_run_id(out_dir: str, now: dt.datetime | None = None) -> str:
    """Timestamp id that cannot overwrite an existing run file."""
    now = now or dt.datetime.now()
    base = now.strftime("%Y%m%d-%H%M%S")
    candidate = base
    n = 0
    while glob.glob(os.path.join(out_dir, f"run-{candidate}*.json")):
        n += 1
        candidate = f"{base}-{n:02d}"
    return candidate


def write_json_atomic(path: str, data: dict) -> None:
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".run-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1, ensure_ascii=False)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def save(rows: list[dict], out_dir: str, tag: str, run_id: str,
         meta: dict | None = None, status: str = "completed",
         started_at: str | None = None, finished_at: str | None = None):
    os.makedirs(out_dir, exist_ok=True)
    now = dt.datetime.now().astimezone().isoformat(timespec="seconds")
    doc = {
        "schema_version": SCHEMA_VERSION,
        "run_id": run_id,
        "tag": tag,
        "status": status,
        "started_at": started_at or now,
        "finished_at": finished_at or now,
        "meta": meta or {},
        "rows": rows,
    }
    jpath = os.path.join(out_dir, f"run-{run_id}.json")
    cpath = os.path.join(out_dir, "runs.csv")
    with locking.writer_lock(out_dir):
        write_json_atomic(jpath, doc)
        new = not os.path.isfile(cpath)
        with open(cpath, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            if new:
                w.writeheader()
            ts = dt.datetime.now().isoformat(timespec="seconds")
            for r in rows:
                row = {**r, "ts": r.get("ts", ts), "run_id": r.get("run_id", run_id),
                       "tag": r.get("tag", tag)}
                if isinstance(row.get("gpu_delta_mb"), dict):
                    row["gpu_delta_mb"] = json.dumps(row["gpu_delta_mb"])
                w.writerow({k: row.get(k, "") for k in FIELDS})
            f.flush()
            os.fsync(f.fileno())
    return jpath, cpath


def read_run(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def rebuild_csv(out_dir: str, rows: list[dict]) -> str:
    path = os.path.join(out_dir, "runs.csv")
    with locking.writer_lock(out_dir):
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            w.writeheader()
            for r in rows:
                row = dict(r)
                if isinstance(row.get("gpu_delta_mb"), dict):
                    row["gpu_delta_mb"] = json.dumps(row["gpu_delta_mb"])
                w.writerow({k: row.get(k, "") for k in FIELDS})
    return path
