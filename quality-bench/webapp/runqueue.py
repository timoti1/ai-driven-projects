"""Persistent run queue: items live in a JSON file next to the bench, so a page
refresh or a server restart never loses the queued models."""
import datetime as dt
import json
import os
import threading
import time

from webapp import store

_lock = threading.Lock()
_LAST_ID = 0


def path():
    return os.environ.get("QUALITY_BENCH_QUEUE") or os.path.join(store.HERE, ".run-queue.json")


def now():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def _load():
    try:
        with open(path(), encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or not isinstance(data.get("items"), list):
            raise ValueError("bad queue file")
        return data
    except (OSError, ValueError):
        return {"version": 1, "active": False, "items": []}


def _save(data):
    target = path()
    os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
    tmp = target + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, target)


def _new_id():
    global _LAST_ID
    _LAST_ID = max(_LAST_ID + 1, time.time_ns() // 1000)
    return f"q-{_LAST_ID}"


def _public(item):
    out = {k: item.get(k) for k in
           ("id", "model", "note", "run_id", "benches", "seed", "state",
            "run_name", "overall_acc", "error", "created", "started", "finished")}
    out["elapsed_s"] = float(item.get("elapsed_s") or 0.0)
    return out


def _segment_elapsed(started, finished):
    try:
        a = dt.datetime.fromisoformat(str(started))
        b = dt.datetime.fromisoformat(str(finished))
        if a.tzinfo is None and b.tzinfo is not None:
            a = a.replace(tzinfo=b.tzinfo)
        elif b.tzinfo is None and a.tzinfo is not None:
            b = b.replace(tzinfo=a.tzinfo)
        return max(0.0, round((b - a).total_seconds(), 1))
    except (TypeError, ValueError):
        return 0.0


def _accumulate_elapsed(item):
    if item.get("started") and item.get("finished"):
        item["elapsed_s"] = round(
            float(item.get("elapsed_s") or 0.0) + _segment_elapsed(
                item.get("started"), item.get("finished")), 1)


def _state(data):
    return {"active": bool(data.get("active")),
            "items": [_public(i) for i in data.get("items", [])]}


def state():
    with _lock:
        data = _load()
    return _state(data)


def add(request):
    req = dict(request or {})
    model = str(req.get("model") or "").strip()
    if not model:
        raise ValueError("model is required")
    benches = req.get("benches") if isinstance(req.get("benches"), list) else []
    item = {
        "id": _new_id(),
        "request": req,
        "model": model,
        "note": str(req.get("note") or ""),
        "run_id": str(req.get("run_id") or ""),
        "benches": [str(b) for b in benches],
        "seed": "" if req.get("seed") in (None, "") else str(req.get("seed")),
        "state": "queued",
        "run_name": "",
        "overall_acc": None,
        "error": "",
        "created": now(),
        "started": "",
        "finished": "",
        "elapsed_s": 0.0,
    }
    with _lock:
        data = _load()
        data["items"].append(item)
        _save(data)
    return _public(item)



def begin_run(request, run_name, run_id=""):
    """Track a directly started run in the queue and mark a matching item running."""
    req = dict(request or {})
    model = str(req.get("model") or "").strip()
    if not model:
        raise ValueError("model is required")
    if run_id and not req.get("run_id"):
        req["run_id"] = str(run_id)
    benches = req.get("benches") if isinstance(req.get("benches"), list) else []
    with _lock:
        data = _load()
        items = data["items"]
        idx = None
        for n in range(len(items) - 1, -1, -1):
            it = items[n]
            if run_name and it.get("run_name") == run_name:
                idx = n
                break
        if idx is None:
            rid = str(req.get("run_id") or run_id or "")
            for n in range(len(items) - 1, -1, -1):
                it = items[n]
                if it.get("model") == model and str(it.get("run_id") or "") == rid \
                        and it.get("state") in ("queued", "failed"):
                    idx = n
                    break
        started = now()
        if idx is not None:
            item = items[idx]
            if item.get("state") != "running":
                _accumulate_elapsed(item)
            req_merged = dict(item.get("request") or {})
            req_merged.update(req)
            item.update({
                "request": req_merged,
                "model": model,
                "note": str(req.get("note") or item.get("note") or ""),
                "run_id": str(req.get("run_id") or item.get("run_id") or run_id or ""),
                "benches": [str(b) for b in benches] if benches else list(item.get("benches") or []),
                "seed": "" if req.get("seed") in (None, "") else str(req.get("seed")),
                "state": "running",
                "run_name": run_name,
                "overall_acc": None,
                "error": "",
                "started": started,
                "finished": "",
                "elapsed_s": float(item.get("elapsed_s") or 0.0),
            })
        else:
            item = {
                "id": _new_id(),
                "request": req,
                "model": model,
                "note": str(req.get("note") or ""),
                "run_id": str(req.get("run_id") or run_id or ""),
                "benches": [str(b) for b in benches],
                "seed": "" if req.get("seed") in (None, "") else str(req.get("seed")),
                "state": "running",
                "run_name": run_name,
                "overall_acc": None,
                "error": "",
                "created": started,
                "started": started,
                "finished": "",
                "elapsed_s": 0.0,
            }
            items.append(item)
        _save(data)
    return _public(item)

def mark_running(item_id):
    """Mark an item running without restarting its original start timestamp."""
    with _lock:
        data = _load()
        for item in data["items"]:
            if item.get("id") == item_id:
                if item.get("state") != "running":
                    _accumulate_elapsed(item)
                item.update({
                    "state": "running",
                    "started": now(),
                    "finished": "",
                    "error": "",
                    "overall_acc": None,
                })
                _save(data)
                return _public(item)
    return None


def remove(item_id):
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


def move(item_id, direction):
    if direction not in ("up", "down"):
        raise ValueError("direction must be up or down")
    with _lock:
        data = _load()
        items = data["items"]
        idx = next((n for n, item in enumerate(items)
                    if item.get("id") == item_id), None)
        if idx is None:
            raise ValueError("queue item not found")
        if items[idx].get("state") != "queued":
            raise ValueError("only queued items can be moved")
        step = -1 if direction == "up" else 1
        j = idx + step
        while 0 <= j < len(items) and items[j].get("state") != "queued":
            j += step
        if 0 <= j < len(items):
            items[idx], items[j] = items[j], items[idx]
            _save(data)
        return _state(data)


def clear():
    with _lock:
        data = _load()
        data["items"] = [i for i in data["items"] if i.get("state") == "running"]
        data["active"] = False
        _save(data)
    return state()


def arm(value=True):
    with _lock:
        data = _load()
        data["active"] = bool(value)
        _save(data)
    return state()


def update(item_id, **fields):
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


def queued_requests():
    """[(item_id, request)] of queued items, in queue order."""
    with _lock:
        data = _load()
    return [(i["id"], dict(i["request"])) for i in data["items"]
            if i.get("state") == "queued" and isinstance(i.get("request"), dict)]


def needs_start():
    """The batch is armed and at least one queued item remains."""
    with _lock:
        data = _load()
    return bool(data.get("active")) and any(i.get("state") == "queued" for i in data["items"])


def finish_batch_if_done():
    """Disarm once no queued or running item is left."""
    with _lock:
        data = _load()
        if not data.get("active"):
            return
        if any(i.get("state") in ("queued", "running") for i in data["items"]):
            return
        data["active"] = False
        _save(data)


def running_items():
    with _lock:
        data = _load()
    return [dict(i) for i in data["items"] if i.get("state") == "running"]
