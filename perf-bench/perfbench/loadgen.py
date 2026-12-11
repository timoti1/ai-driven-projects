"""Shared load generator engine for the CLI (hammer.py) and the web UI."""
import datetime as dt
import json
import threading
import time
import urllib.request

from perfbench import util


def _now():
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")

DEFAULT_PROMPT = ("Write a long, detailed essay about distributed systems, "
                  "cache coherence, and the failure modes of replicated logs.")

DEFAULTS = {
    "host": "127.0.0.1",
    "port": 8080,
    "model": "",
    "path_prefix": "",
    "prompt": DEFAULT_PROMPT,
    "max_tokens": 512,
    "concurrency": 2,
    "duration": 120,
    "timeout": 900,
    "temperature": 0.7,
    "gpu": "auto",
}


def merge(params: dict | None) -> dict:
    merged = dict(DEFAULTS)
    for k, v in (params or {}).items():
        if v is not None and v != "":
            merged[k] = v
    return merged


def resolve_target(params: dict, cfg: dict | None = None,
                   presets: dict | None = None) -> dict:
    """Fill values from the config's 'load' section, target and presets."""
    params = dict(params or {})
    cfg = cfg or {}
    load_section = cfg.get("load") if isinstance(cfg.get("load"), dict) else {}
    for key, value in load_section.items():
        if key in DEFAULTS and value not in (None, "") and not params.get(key):
            params[key] = value
    if not params.get("host") or not params.get("model"):
        target = cfg.get("target") or cfg
        host = params.get("host") or target.get("host")
        model = params.get("model") or target.get("model")
        if host and not str(host).startswith("put-"):
            params["host"] = host
        if model and not str(model).startswith("put-"):
            params["model"] = model
        for key in ("port", "scheme", "path_prefix"):
            if key not in params and target.get(key):
                params[key] = target[key]
    if not params.get("model") and presets:
        for preset in presets.values():
            model = preset.get("model", "")
            if model and not str(model).startswith("put-"):
                params["model"] = model
                params.setdefault("host", preset.get("host", "127.0.0.1"))
                params.setdefault("port", preset.get("port", 8080))
                break
    return params


def run_load(params: dict, emit_log=lambda msg: None, emit_text=lambda text: None,
             emit_row=lambda row: None, on_progress=None, cancel_event=None) -> dict:
    """Drive an OpenAI-compatible endpoint; returns {"ok", "errors", "rows"}."""
    params = merge(params)
    url = (f"http://{params['host']}:{params['port']}"
           f"{params.get('path_prefix', '')}/v1/chat/completions")
    duration = max(1, int(params["duration"]))
    concurrency = max(1, min(int(params["concurrency"]), 32))
    timeout = int(params["timeout"])
    prompt = params["prompt"]
    stop = time.time() + duration
    lock = threading.Lock()
    counters = {"ok": 0, "errors": 0}
    rows: list[dict] = []

    def worker():
        while time.time() < stop and not (cancel_event and cancel_event.is_set()):
            req_at = time.time()
            body = json.dumps({
                "model": params["model"],
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": int(params["max_tokens"]),
                "temperature": float(params["temperature"]),
                "stream": True,
                "stream_options": {"include_usage": True},
            }).encode()
            req = urllib.request.Request(
                url, data=body, headers={"Content-Type": "application/json"})
            first_s = None
            text_parts = []
            usage = None
            error = None
            draft_n = draft_acc = 0
            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    for raw in resp:
                        line = raw.decode("utf-8", "replace").strip()
                        if not line.startswith("data:"):
                            continue
                        payload = line[5:].strip()
                        if payload == "[DONE]":
                            break
                        try:
                            chunk = json.loads(payload)
                        except ValueError:
                            continue
                        if chunk.get("usage"):
                            usage = chunk["usage"]
                        timings = chunk.get("timings") or {}
                        draft_n += int(timings.get("draft_n") or 0)
                        draft_acc += int(timings.get("draft_n_accepted") or 0)
                        for ch in chunk.get("choices") or []:
                            delta = (ch.get("delta") or {}).get("content")
                            if delta:
                                if first_s is None:
                                    first_s = time.time()
                                text_parts.append(delta)
            except Exception as exc:
                error = f"{type(exc).__name__}: {exc}"
            done = time.time()
            decode_s = (done - first_s) if first_s else 0.0
            completion = int((usage or {}).get("completion_tokens")
                             or sum(len(p) for p in text_parts) // 4)
            prompt_tokens = int((usage or {}).get("prompt_tokens")
                                or len(prompt) // 4)
            acc = (f", draft acc {100 * draft_acc / draft_n:.0f}%"
                   if draft_n else "")
            with lock:
                counters["errors" if error else "ok"] += 1
                emit_log(error or (
                    f"req ok: {completion} tok, {decode_s:.1f}s, "
                    f"ttft {(first_s - req_at):.2f}s{acc}" if first_s else "failed"))
                if on_progress:
                    on_progress({"ok": counters["ok"], "errors": counters["errors"],
                                 "elapsed_s": round(done - (stop - duration), 1)})
                if text_parts:
                    emit_text("".join(text_parts)[-4000:])
            row = {"metric": "hammer_request", "done": _now(),
                   "ok": not error,
                   "ttft_s": round(first_s - req_at, 2) if first_s else None,
                   "gen_tps": round(completion / decode_s, 1) if decode_s else None,
                   "prompt_tokens": prompt_tokens,
                   "completion_tokens": completion,
                   "draft_acc_pct": round(100 * draft_acc / draft_n, 1) if draft_n else None,
                   "gpu": util.gpu_snapshot(params.get("gpu") or "auto")}
            rows.append(row)
            emit_row(row)

    threads = [threading.Thread(target=worker, daemon=True)
               for _ in range(concurrency)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    return {**counters, "rows": rows, "url": url}
