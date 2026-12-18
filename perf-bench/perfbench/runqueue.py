"""Persistent run queue: items live in a JSON file next to the repository, so a
page refresh or a server restart never loses the queued benchmarks."""
from __future__ import annotations

import datetime as dt
import json
import os
import threading
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_lock = threading.Lock()
_LAST_ID = 0


def path() -> str:
    return os.environ.get("PERF_BENCH_QUEUE") or os.path.join(HERE, ".run-queue.json")


def now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def _load() -> dict:
    try:
        with open(path(), encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            raise ValueError("bad queue file")
        return data
    except (OSError, ValueError):
        return {"version": 1, "active": False, "items": []}


def _save(data: dict) -> None:
    target = path()
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    tmp = target + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, target)


def _new_id() -> str:
    global _LAST_ID
    _LAST_ID = max(_LAST_ID + 1, time.time_ns() // 1000)
    return f"q-{_LAST_ID}"


PUBLIC_FIELDS = ("id", "model", "target", "tests", "tag", "note", "job_id", "run_id",
                 "state", "decode_tps", "prefill_tps", "mtp_acc", "health_ok",
                 "error", "created", "started", "finished")


def _public(item: dict) -> dict:
    return {k: item.get(k) for k in PUBLIC_FIELDS}


def state() -> dict:
    with _lock:
        data = _load()
    return {"active": bool(data.get("active")),
            "items": [_public(i) for i in data["items"]]}


def add(request: dict, meta: dict | None = None) -> dict:
    req = dict(request or {})
    meta = meta or {}
    tests = meta.get("tests") if isinstance(meta.get("tests"), list) else []
    item = {
        "id": _new_id(),
        "request": req,
        "model": str(meta.get("model") or req.get("model") or ""),
        "target": str(meta.get("target") or ""),
        "tag": str(meta.get("tag") or req.get("tag") or ""),
        "note": str(meta.get("note") or req.get("note") or ""),
        "tests": [str(t) for t in tests],
        "job_id": "",
        "run_id": "",
        "state": "queued",
        "decode_tps": None,
        "prefill_tps": None,
        "mtp_acc": None,
        "health_ok": None,
        "error": "",
        "created": now(),
        "started": "",
        "finished": "",
    }
    with _lock:
        data = _load()
        data["items"].append(item)
        _save(data)
    return _public(item)


def remove(item_id: str) -> bool:
    removed = False
    with _lock:
        data = _load()
        keep = []
        for item in data["items"]:
            if item.get("id") == item_id and item.get("state") != "running":
                removed = True
                continue
            keep.append(item)
        if removed:
            data["items"] = keep
            _save(data)
    return removed


def clear() -> dict:
    with _lock:
        data = _load()
        data["items"] = [i for i in data["items"] if i.get("state") == "running"]
        data["active"] = False
        _save(data)
    return state()


def arm(value: bool = True) -> dict:
    with _lock:
        data = _load()
        data["active"] = bool(value)
        _save(data)
    return state()


def update(item_id: str, **fields) -> bool:
    changed = False
    with _lock:
        data = _load()
        for item in data["items"]:
            if item.get("id") == item_id:
                item.update(fields)
                changed = True
                break
        if changed:
            _save(data)
    return changed


def queued_requests() -> list[tuple[str, dict]]:
    """[(item_id, request)] of queued items, in queue order."""
    with _lock:
        data = _load()
    return [(i["id"], dict(i["request"])) for i in data["items"]
            if i.get("state") == "queued" and isinstance(i.get("request"), dict)]


def needs_start() -> bool:
    with _lock:
        data = _load()
    return bool(data.get("active")) and any(i.get("state") == "queued" for i in data["items"])


def finish_batch_if_done() -> None:
    with _lock:
        data = _load()
        if not data.get("active"):
            return
        if any(i.get("state") in ("queued", "running") for i in data["items"]):
            return
        data["active"] = False
        _save(data)


def running_items() -> list[dict]:
    with _lock:
        data = _load()
    return [dict(i) for i in data["items"] if i.get("state") == "running"]
