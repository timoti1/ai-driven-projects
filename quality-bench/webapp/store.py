"""Filesystem store: runs/, results/, meta/, .prev_runs/ read as one API."""
import datetime as dt
import glob
import json
import os
import re
import sys
import time

import compare  # llama-swap config names, model aliases, cell formatting
import report as report_mod
import score as scorer

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(HERE, "runs")
RESULTS = os.path.join(HERE, "results")
META = os.path.join(HERE, "meta")
PREV = os.path.join(HERE, ".prev_runs")
QUESTION_DIR = os.path.join(HERE, "questions")
TRUTH_DIR = os.path.join(HERE, "truth")

# bench key -> (label, short label); order is the run.sh launch order
BENCHES = [
    ("mmlu", "MMLU", "MMLU"),
    ("gsm8k", "GSM8K", "GSM8K"),
    ("arc", "ARC-Challenge", "ARC"),
    ("hellaswag", "HellaSwag", "Hella"),
    ("math", "MATH", "MATH"),
    ("winogrande", "WinoGrande", "Wino"),
    ("bbh", "BBH", "BBH"),
    ("mmlu_pro", "MMLU-Pro", "MMLU-P"),
    ("supergpqa", "SuperGPQA", "SGPQA"),
    ("gpqa", "GPQA", "GPQA"),
    ("aime", "AIME", "AIME"),
    ("humaneval", "HumanEval", "HumEv"),
    ("terminal", "Terminal", "Term"),
    ("terminal_hard", "Terminal-hard", "TermH"),
    ("classeval", "ClassEval", "Class"),
    ("polyglot", "Polyglot", "Poly"),
]
BENCH_KEYS = [b[0] for b in BENCHES]
BENCH_LABEL = {b[0]: b[1] for b in BENCHES}
BENCH_SHORT = {b[0]: b[2] for b in BENCHES}
TEXT_BENCHES = {"mmlu", "gsm8k", "arc", "hellaswag", "math", "winogrande", "bbh", "mmlu_pro", "supergpqa", "gpqa", "aime"}
AGENT_BENCHES = {"terminal", "terminal_hard"}
CODE_BENCHES = {"classeval", "polyglot"}


# ---------- static sample metadata -----------------------------------------
def _json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


_BENCH_FILE_CACHE = {}
_BENCHES_CACHE = None


def _load_bench_file(kind, bench):
    # the fixed sample never changes while the server runs; it is read from a
    # slow mount, so keep the parsed lists in memory
    cache_key = (kind, bench)
    if cache_key not in _BENCH_FILE_CACHE:
        path = os.path.join(QUESTION_DIR if kind == "questions" else TRUTH_DIR,
                            f"{kind}_{bench}.json")
        _BENCH_FILE_CACHE[cache_key] = _json(path) if os.path.exists(path) else []
    return _BENCH_FILE_CACHE[cache_key]


def _path_sig(path):
    try:
        st = os.stat(path)
        return (st.st_mtime_ns, st.st_size)
    except OSError:
        return None


def _dir_mtime_ns(path):
    try:
        return os.stat(path).st_mtime_ns
    except OSError:
        return 0


def benches():
    global _BENCHES_CACHE
    if _BENCHES_CACHE is None:
        out = []
        for key, label, short in BENCHES:
            questions = _load_bench_file("questions", key)
            truth = _load_bench_file("truth", key)
            out.append({
                "key": key, "label": label, "short": short,
                "questions": len(questions), "truth": len(truth),
                "kind": ("code" if key == "humaneval" or key in CODE_BENCHES
                         else "agent" if key in AGENT_BENCHES else "text"),
                "questions_path": f"questions/questions_{key}.json",
                "truth_path": f"truth/truth_{key}.json",
            })
        _BENCHES_CACHE = out
    return [dict(b) for b in _BENCHES_CACHE]


def safe_model(model):
    return str(model).replace("/", "-").replace(":", "-")


# ---------- run names and meta ---------------------------------------------
def read_meta(run_name):
    path = os.path.join(META, f"meta_{run_name}.json")
    return _json(path) if os.path.exists(path) else {}


def read_results(run_name):
    path = os.path.join(RESULTS, f"results_{run_name}.json")
    return _json(path) if os.path.exists(path) else {}


def read_manifest(run_name):
    path = os.path.join(RUNS, run_name, "run_meta.json")
    return _json(path) if os.path.exists(path) else {}


def config_label(run_name, meta=None):
    """llama-swap config name, else the resolved model file, else the alias."""
    meta = meta if meta is not None else read_meta(run_name)
    alias = compare.resolve_model(run_name)
    swap = compare.resolve_swap_name(run_name)
    return swap or meta.get("model_file") or compare.MODEL_FILES.get(alias, alias)


def new_run_id():
    return dt.datetime.now().strftime("%Y%m%d-%H%M%S")


def resolve_run(model, run_id="", resume=False):
    """Same RUN_ID resolution as run.sh: timestamp, or the newest run on RESUME."""
    safe = safe_model(model)
    run_id = str(run_id or "").strip()
    if not run_id and resume:
        existing = sorted(glob.glob(os.path.join(RUNS, safe + "_*")),
                          key=os.path.getmtime, reverse=True)
        if existing:
            run_id = os.path.basename(existing[0]).split("_", 1)[1]
    if not run_id:
        run_id = new_run_id()
    return f"{safe}_{run_id}", run_id


def known_runs():
    names = {os.path.basename(p) for p in glob.glob(os.path.join(RUNS, "*"))
             if os.path.isdir(p)}
    for path in glob.glob(os.path.join(RESULTS, "results_*.json")):
        names.add(os.path.basename(path)[len("results_"):-len(".json")])
    for path in glob.glob(os.path.join(META, "meta_*.json")):
        names.add(os.path.basename(path)[len("meta_"):-len(".json")])
    return sorted(names)


# ---------- per-run progress ------------------------------------------------
def _answers_by_id(answers, ids=None):
    raw = {str(k): v for k, v in (answers or {}).items()}
    if ids is None:
        out = dict(raw)
        for k, v in raw.items():
            if "_" in k:
                out.setdefault(k.rsplit("_", 1)[-1], v)
        return out
    ids = [str(x) for x in ids]
    idset = set(ids)
    out = {k: v for k, v in raw.items() if k in idset}
    by_suffix = {}
    for tid in ids:
        tail = tid.rsplit("/", 1)[-1] if "/" in tid else tid.rsplit("_", 1)[-1]
        by_suffix.setdefault(tail, []).append(tid)
    for k, v in raw.items():
        if k in out:
            continue
        cands = []
        if "/" in k:
            cands.append(k.rsplit("/", 1)[-1])
        if "_" in k:
            cands.append(k.rsplit("_", 1)[-1])
        for c in cands:
            matches = by_suffix.get(c, [])
            if len(matches) == 1 and matches[0] not in out:
                out[matches[0]] = v
                break
    return out


def _results_answered(results):
    out = {}
    per = (results or {}).get("per_benchmark") or {}
    if not isinstance(per, dict):
        return out
    for label, key in SCORE_KEY_TO_BENCH.items():
        entry = per.get(label)
        if not isinstance(entry, dict):
            continue
        value = entry.get("answered")
        if value is None and entry.get("complete"):
            value = entry.get("total")
        if value is not None:
            try:
                out[key] = int(value)
            except (TypeError, ValueError):
                pass
    return out


def _results_fresh(run_name, run_dir, results):
    if not results:
        return False
    rp = os.path.join(RESULTS, f"results_{run_name}.json")
    try:
        rst = os.stat(rp).st_mtime_ns
    except OSError:
        return False
    try:
        if os.stat(os.path.join(run_dir, "answers.json")).st_mtime_ns > rst:
            return False
    except OSError:
        pass
    return True


def _humaneval_count(run_dir):
    path = os.path.join(run_dir, "solutions.py")
    text = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            text = f.read()
    truth = {str(t["id"]): t for t in _load_bench_file("truth", "humaneval")}
    questions = _load_bench_file("questions", "humaneval")
    count = 0
    for item in questions:
        qid = str(item.get("id"))
        ep = (truth.get(qid) or {}).get("entry_point") \
            or _entry_point(item.get("prompt", ""))
        if ep and re.search(rf"def {re.escape(ep)}\(", text):
            count += 1
    return min(count, len(questions))


def answered_counts(run_name, run_dir=None, results=None):
    """Answered question count per bench, exactly as run.sh counts them."""
    run_dir = run_dir or os.path.join(RUNS, run_name)
    if results is None:
        results = read_results(run_name)
    from_results = _results_answered(results) if _results_fresh(run_name, run_dir, results) else {}
    counts = {}
    answers = None
    answers_path = os.path.join(run_dir, "answers.json")
    for key, _, _ in BENCHES:
        if key in from_results:
            counts[key] = from_results[key]
            continue
        if key in TEXT_BENCHES:
            if answers is None:
                answers = _json(answers_path) if os.path.exists(answers_path) else {}
            qids = [q["id"] for q in _load_bench_file("questions", key)]
            counts[key] = len(_answers_by_id(answers.get(key, {}) or {}, qids))
        elif key in CODE_BENCHES:
            questions = _load_bench_file("questions", key)
            tasks_dir = os.path.join(run_dir, key, "tasks")
            count = 0
            if os.path.isdir(tasks_dir):
                count = len(glob.glob(os.path.join(tasks_dir, "*", ".done")))
            counts[key] = min(count, len(questions))
        elif key == "humaneval":
            counts[key] = _humaneval_count(run_dir)
        else:
            bench_dir = os.path.join(run_dir, key)
            try:
                counts[key] = sum(1 for name in os.listdir(bench_dir)
                                  if name.endswith(".txt"))
            except OSError:
                counts[key] = 0
    return counts


def _progress_from_counts(run_name, counts):
    totals = {b["key"]: b["questions"] for b in benches()}
    per = {key: {"answered": counts.get(key, 0), "total": totals.get(key, 0)}
           for key in BENCH_KEYS}
    answered = sum(min(v["answered"], v["total"]) for v in per.values())
    total = sum(v["total"] for v in per.values())
    if not answered:
        status = "raw"
    elif answered >= total:
        status = "complete"
    else:
        status = "partial"
    return {"run_name": run_name, "per_bench": per, "answered": answered,
            "total": total, "status": status}


def run_progress(run_name, results=None):
    return _progress_from_counts(run_name, answered_counts(run_name, results=results))


def active_run():
    """The run.sh process running right now (Linux /proc), or None."""
    for pid in sorted(os.listdir("/proc"), key=lambda x: int(x) if x.isdigit() else 0):
        if not pid.isdigit():
            continue
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                args = [a.decode("utf-8", "replace") for a in f.read().split(b"\0") if a]
        except OSError:
            continue
        if len(args) < 3 or os.path.basename(args[1]) != "run.sh":
            continue
        model, run_id = args[2], (args[3] if len(args) > 3 else "")
        benches = None
        try:
            with open(f"/proc/{pid}/environ", "rb") as f:
                env = dict(item.split(b"=", 1) for item in f.read().split(b"\0") if b"=" in item)
            order = env.get(b"BENCH_ORDER", b"").decode()
            if order:
                benches = [b for b in order.split(",") if b in BENCH_KEYS]
        except OSError:
            pass
        return {"run_name": resolve_run(model, run_id)[0], "model": model,
                "run_id": run_id, "pid": int(pid), "benches": benches}
    return None


def current_bench(run_name, bench_keys=None, per=None):
    """Bench whose container is writing right now: newest event stream file."""
    keys = bench_keys or BENCH_KEYS
    run_dir = os.path.join(RUNS, run_name)
    per = per if per is not None else answered_counts(run_name, run_dir)
    totals = {b["key"]: b["questions"] for b in benches()}
    newest, newest_key = 0.0, None
    for key in keys:
        path = os.path.join(run_dir, f"pi_stream_{key}.jsonl")
        if os.path.exists(path):
            mtime = os.path.getmtime(path)
            if mtime > newest:
                newest, newest_key = mtime, key
    if newest_key is None:
        return None
    # between containers the finished bench is still the newest file: move on
    if per.get(newest_key, 0) >= totals.get(newest_key, 0):
        started = keys.index(newest_key) + 1
        for key in keys[started:]:
            if per.get(key, 0) < totals.get(key, 0):
                return key
        return None
    return newest_key


def progress_snapshot(run_name, bench_keys=None, active=False):
    """Overall and current-bench question counts, read straight from the run dir."""
    keys = [k for k in (bench_keys or BENCH_KEYS) if k in BENCH_KEYS]
    progress = run_progress(run_name)
    per = progress["per_bench"]
    totals = {b["key"]: b["questions"] for b in benches()}
    total = sum(per.get(k, {}).get("total") or totals.get(k, 0) for k in keys)
    answered = sum(min(per.get(k, {}).get("answered", 0), per.get(k, {}).get("total", 0))
                   for k in keys)
    bench = current_bench(run_name, keys, {k: per.get(k, {}).get("answered", 0) for k in keys}) \
        if active else None
    current = None
    if bench:
        entry = per.get(bench, {})
        current = {"bench": bench, "label": BENCH_LABEL.get(bench, bench),
                   "answered": min(entry.get("answered", 0), entry.get("total", 0)),
                   "total": entry.get("total") or totals.get(bench, 0)}
    index = keys.index(bench) + 1 if bench in keys else 0
    return {"run_name": run_name, "active": bool(active), "status": progress["status"],
            "overall": {"answered": answered, "total": total,
                        "percent": round(100.0 * answered / total, 1) if total else 0.0},
            "current": current, "index": index, "of": len(keys),
            "benches": keys}


_STREAM_RENDER = None


def _stream_render():
    """bin/_progress.py:render — the same human-readable lines as the CLI log."""
    global _STREAM_RENDER
    if _STREAM_RENDER is None:
        import importlib.util
        path = os.path.join(HERE, "bin", "_progress.py")
        spec = importlib.util.spec_from_file_location("qb_stream_render", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _STREAM_RENDER = module.render
    return _STREAM_RENDER


def _tail_bytes(path, limit_bytes=256 * 1024):
    with open(path, "rb") as f:
        size = os.path.getsize(path)
        f.seek(max(0, size - limit_bytes))
        chunk = f.read().decode("utf-8", "replace")
    lines = chunk.splitlines()
    if size > limit_bytes and lines:
        lines = lines[1:]          # first line is probably cut mid-way
    return lines


def stream_log_lines(run_name, bench, limit=300):
    """Render the pi event stream of one bench with the CLI's log rules."""
    path = os.path.join(RUNS, run_name, f"pi_stream_{bench}.jsonl")
    if not os.path.exists(path):
        return []
    render = _stream_render()
    out = []
    for raw in _tail_bytes(path):
        try:
            event = json.loads(raw)
        except ValueError:
            continue
        text = render(event)
        if text:
            out.append(text)
    return out[-limit:]


def log_tail(run_name, bench=None, limit=300):
    """Run log for the live pane and for history: run.log, else the event stream."""
    log_path = os.path.join(RUNS, run_name, "run.log")
    if os.path.exists(log_path):
        lines = [line.rstrip("\r") for line in _tail_bytes(log_path)]
        return {"run_name": run_name, "source": "run.log", "lines": lines[-limit:]}
    run_dir = os.path.join(RUNS, run_name)
    candidates = []
    if bench:
        candidates.append(bench)
    current = current_bench(run_name)
    if current and current not in candidates:
        candidates.append(current)
    streams = sorted(glob.glob(os.path.join(run_dir, "pi_stream_*.jsonl")),
                     key=os.path.getmtime, reverse=True)
    for path in streams:
        name = os.path.basename(path)[len("pi_stream_"):-len(".jsonl")]
        if name not in candidates:
            candidates.append(name)
    for name in candidates:
        lines = stream_log_lines(run_name, name, limit)
        if lines:
            return {"run_name": run_name, "source": f"pi_stream_{name}.jsonl",
                    "lines": lines}
    return {"run_name": run_name, "source": "none", "lines": []}


def resume_info(run_name):
    """How to continue this run with run.sh (RESUME=1): model, run id, seed, benches."""
    manifest = read_manifest(run_name)
    model = manifest.get("model") or ""
    if not model:
        alias = compare.resolve_model(run_name)
        safe = safe_model(alias)
        if run_name.startswith(safe + "_"):
            model = alias
    run_id = ""
    if model:
        prefix = safe_model(model) + "_"
        if run_name.startswith(prefix):
            run_id = run_name[len(prefix):]
    benches = manifest.get("benches") or ""
    if isinstance(benches, str):
        benches = benches.split(",")
    keys = [k for k in benches if k in BENCH_KEYS] or None
    return {"model": model, "run_id": run_id, "seed": manifest.get("seed", ""),
            "ctx": manifest.get("context_size", ""),
            "benches": keys, "resumable": bool(model and run_id)}


def recent_partial_run(max_age_h=2.0):
    """Newest partial run modified within max_age_h hours: for a Resume prompt."""
    best, best_mtime = None, 0.0
    for name in known_runs():
        run_dir = os.path.join(RUNS, name)
        probe = os.path.join(run_dir, "run_meta.json") \
            if os.path.isdir(run_dir) else os.path.join(META, f"meta_{name}.json")
        if not os.path.exists(probe):
            continue
        mtime = os.path.getmtime(probe)
        if mtime > best_mtime:
            best, best_mtime = name, mtime
    if best is None or time.time() - best_mtime > max_age_h * 3600:
        return None
    progress = run_progress(best)
    if progress["status"] != "partial":
        return None
    info = resume_info(best)
    snap = progress_snapshot(best, info["benches"], active=False)
    snap.update({"model": info["model"], "run_id": info["run_id"],
                 "status": progress["status"], "seed": info["seed"],
                 "ctx": info.get("ctx", ""),
                 "resume": info["resumable"], "scored": bool(read_results(best))})
    return snap


def loops(run_name, run_dir=None):
    run_dir = run_dir or os.path.join(RUNS, run_name)
    try:
        names = set(os.listdir(run_dir))
    except OSError:
        names = set()
    out = []
    for key in BENCH_KEYS:
        fname = f".loop_{key}"
        if fname in names:
            with open(os.path.join(run_dir, fname), encoding="utf-8") as f:
                out.append({"bench": key, "reason": f.read().strip()})
    return out


def run_times(run_name, run_dir=None):
    run_dir = run_dir or os.path.join(RUNS, run_name)
    results = read_results(run_name)
    out = {}
    for label, key in SCORE_KEY_TO_BENCH.items():
        entry = (results.get("per_benchmark") or {}).get(label) or {}
        value = entry.get("time_s")
        if value is not None:
            out[key] = value
    missing = [key for key in BENCH_KEYS if key not in out]
    if missing:
        try:
            names = set(os.listdir(run_dir))
        except OSError:
            names = set()
        for key in missing:
            fname = f"time_{key}.txt"
            if fname not in names:
                continue
            try:
                with open(os.path.join(run_dir, fname), encoding="utf-8") as f:
                    content = f.read().strip()
            except OSError:
                continue
            m = re.search(r"(\d+\.?\d*)", content)
            if m:
                out[key] = float(m.group(1))
    return out


def run_files(run_name, run_dir=None):
    run_dir = run_dir or os.path.join(RUNS, run_name)
    out = []
    try:
        entries = sorted(os.scandir(run_dir), key=lambda e: e.name)
    except OSError:
        entries = []
    for entry in entries:
        try:
            if entry.is_dir():
                out.append({"name": entry.name + "/", "directory": True})
            else:
                out.append({"name": entry.name, "bytes": entry.stat().st_size})
        except OSError:
            continue
    return out


def _merge_scored_answers(progress, results):
    """A scored bench cannot have fewer answers than it has correct ones; keep
    the answered counts consistent with results if files are transiently absent."""
    per = progress["per_bench"]
    ok_any = False
    for label, key in SCORE_KEY_TO_BENCH.items():
        cell = per.get(key) or {"answered": 0, "total": 0}
        entry = (results.get("per_benchmark") or {}).get(label) or {}
        correct = entry.get("correct")
        if correct is None:
            continue
        cell["answered"] = min(cell.get("total", 0),
                               max(cell.get("answered", 0), int(correct)))
        per[key] = cell
        ok_any = True
    if not ok_any:
        return progress
    answered = sum(min(v["answered"], v["total"]) for v in per.values())
    total = sum(v["total"] for v in per.values())
    return {**progress, "per_bench": per, "answered": answered, "total": total,
            "status": "complete" if total and answered >= total else
            ("partial" if answered else "raw")}


_RUN_ENTRY_CACHE = {}


def _run_entry_stamp(run_name):
    run_dir = os.path.join(RUNS, run_name)
    stamp = [
        RUNS, run_name,
        _path_sig(os.path.join(RESULTS, f"results_{run_name}.json")),
        _path_sig(os.path.join(META, f"meta_{run_name}.json")),
        _path_sig(os.path.join(run_dir, "answers.json")),
        _path_sig(os.path.join(run_dir, "run_meta.json")),
        _dir_mtime_ns(run_dir),
    ]
    if stamp[2] is None:
        for bench in sorted(AGENT_BENCHES | CODE_BENCHES):
            stamp.append(_dir_mtime_ns(os.path.join(run_dir, bench)))
        stamp.append(int(time.time() // 30))
    return tuple(stamp)


def run_entry(run_name):
    key = (RUNS, run_name)
    stamp = _run_entry_stamp(run_name)
    cached = _RUN_ENTRY_CACHE.get(key)
    if cached and cached[0] == stamp:
        return dict(cached[1])
    run_dir = os.path.join(RUNS, run_name)
    meta = read_meta(run_name)
    results = read_results(run_name)
    progress = run_progress(run_name, results=results)
    if results:
        progress = _merge_scored_answers(progress, results)
    times = run_times(run_name)
    manifest = read_manifest(run_name)
    created = None
    raw_created = manifest.get("created") or meta.get("created")
    if raw_created:
        try:
            created = dt.datetime.fromisoformat(str(raw_created)).timestamp()
        except (TypeError, ValueError):
            created = None
    if created is None:
        created = os.path.getmtime(run_dir) if os.path.isdir(run_dir) else None
    if created is None:
        for path in (os.path.join(META, f"meta_{run_name}.json"),
                     os.path.join(RESULTS, f"results_{run_name}.json")):
            if os.path.exists(path):
                created = os.path.getmtime(path)
                break
    overall = results.get("overall") or {}
    return {
        "run_name": run_name,
        "model": compare.resolve_model(run_name),
        "config": config_label(run_name, meta),
        "model_file": meta.get("model_file") or manifest.get("model_file") or "",
        "status": progress["status"],
        "scored": bool(results),
        "answered": progress["answered"],
        "total": progress["total"],
        "overall_acc": overall.get("acc"),
        "time_s": overall.get("time_s"),
        "context_size": meta.get("context_size"),
        "compactions": meta.get("compactions"),
        "seed": meta.get("seed"),
        "temperature": meta.get("temperature"),
        "notes": meta.get("notes", ""),
        "params": meta.get("params") if isinstance(meta.get("params"), dict) else {},
        "endpoint": manifest.get("endpoint", ""),
        "loops": loops(run_name),
        "times": times,
        "per_bench": progress["per_bench"],
        "created": (dt.datetime.fromtimestamp(created).isoformat(timespec="seconds")
                    if created else ""),
        "detail_url": f"#/runs/{run_name}",
    }
    _RUN_ENTRY_CACHE[key] = (stamp, entry)
    return dict(entry)


def list_runs(q="", status=None, model=None, scored=None):
    entries = [run_entry(name) for name in known_runs()]
    needle = (q or "").strip().lower()
    out = []
    for entry in entries:
        if needle and needle not in " ".join(
                [entry["run_name"], entry["model"], entry["config"],
                 entry["notes"]]).lower():
            continue
        if status and entry["status"] != status:
            continue
        if model and entry["model"] != model:
            continue
        if scored is True and not entry["scored"]:
            continue
        if scored is False and entry["scored"]:
            continue
        out.append(entry)
    out.sort(key=lambda e: e["created"] or "", reverse=True)
    return out


def run_detail(run_name):
    run_dir = os.path.join(RUNS, run_name)
    if not os.path.isdir(run_dir) and not os.path.exists(
            os.path.join(RESULTS, f"results_{run_name}.json")):
        raise FileNotFoundError(run_name)
    entry = run_entry(run_name)
    entry["meta"] = read_meta(run_name)
    entry["manifest"] = read_manifest(run_name)
    entry["results"] = read_results(run_name)
    entry["files"] = run_files(run_name)
    entry["bench_labels"] = BENCH_LABEL
    entry["resume"] = resume_info(run_name)
    return entry


# ---------- per-question view ----------------------------------------------
def question_rows(run_name, bench, limit=500, offset=0, only_missing=False):
    """Questions with the recorded answer and per-question correctness."""
    run_dir = os.path.join(RUNS, run_name)
    questions = _load_bench_file("questions", bench)
    truth = {str(t["id"]): t for t in _load_bench_file("truth", bench)}
    rows = []
    if bench in CODE_BENCHES:
        for item in questions:
            qid = str(item["id"])
            done = os.path.exists(os.path.join(run_dir, bench, "tasks", qid, ".done"))
            rows.append({"id": qid, "task": item.get("name") or item.get("class_name") or qid,
                         "answered": done, "answer": "done" if done else None,
                         "truth": "hidden code tests", "correct": None,
                         "prompt": _prompt(item)})
    elif bench == "humaneval":
        path = os.path.join(run_dir, "solutions.py")
        text = ""
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                text = f.read()
        truth_map = {str(t["id"]): t for t in truth.values()}
        for item in questions:
            qid = str(item["id"])
            ep = (truth_map.get(qid) or {}).get("entry_point") \
                or _entry_point(item.get("prompt", ""))
            answered = bool(ep) and bool(re.search(rf"def {re.escape(ep)}\(", text))
            rows.append({"id": qid, "entry_point": ep, "answered": answered,
                         "answer": ep if answered else None, "truth": ep})
    elif bench in AGENT_BENCHES:
        for item in questions:
            task = item.get("sandbox", "")
            path = os.path.join(run_dir, bench, f"{task}.txt")
            answer = ""
            if os.path.exists(path):
                with open(path, encoding="utf-8") as f:
                    answer = f.read().strip()
            expected = str(truth.get(str(item["id"]), {}).get("answer", ""))
            rows.append({"id": str(item["id"]), "task": item.get("task", ""),
                         "sandbox": task, "answer": answer, "truth": expected,
                         "correct": _equal(agent=True, mine=answer, expected=expected),
                         "answered": bool(answer)})
    else:
        answers = _json(os.path.join(run_dir, "answers.json")) \
            if os.path.exists(os.path.join(run_dir, "answers.json")) else {}
        answers = _answers_by_id(answers.get(bench, {}) or {},
                                 [q["id"] for q in questions])
        for item in questions:
            qid = str(item["id"])
            expected = truth.get(qid, {})
            mine = answers.get(qid, answers.get(item["id"]))
            qtext = item.get("question", "")
            rows.append({"id": qid, "answer": mine,
                         "truth": expected.get("answer"),
                         "invalid": bool(expected.get("invalid")),
                         "correct": (not expected.get("invalid")) and mine is not None and _equal(
                             bench=bench, mine=mine,
                             expected=expected.get("answer"),
                             accept=expected.get("accept"), question=qtext),
                         "answered": mine is not None,
                         "prompt": _prompt(item)})
    if only_missing:
        rows = [r for r in rows if not r["answered"]]
    return rows[offset:offset + limit], len(rows)


def _entry_point(prompt):
    names = re.findall(r"^def (\w+)\(", prompt or "", re.M)
    return names[-1] if names else ""


def _prompt(item):
    for key in ("question", "ctx", "sentence", "input", "prompt", "task"):
        if item.get(key):
            return str(item[key])[:400]
    return ""


def _equal(bench=None, agent=False, mine="", expected="", accept=None, question=""):
    vals = [expected] + list(accept or [])
    vals = [v for v in vals if v is not None]
    if not vals:
        return False
    if agent:
        for exp in vals:
            a, g = scorer.to_number(mine), scorer.to_number(str(exp))
            if a is not None and g is not None and abs(a - g) < 1e-6:
                return True
            if scorer.norm_str(mine) == scorer.norm_str(str(exp)):
                return True
        return False
    if bench == "math":
        return scorer.math_equal_answer(mine, vals, question)
    if bench in ("gsm8k", "aime"):
        for exp in vals:
            a, g = scorer.to_number(mine), scorer.to_number(exp)
            if a is not None and g is not None and abs(a - g) < 1e-6:
                return True
            if scorer.norm_str(mine) == scorer.norm_str(exp):
                return True
        return False
    if bench == "bbh":
        return any(scorer._norm_bbh(mine) == scorer._norm_bbh(exp) for exp in vals)
    return any(scorer.norm_str(mine) == scorer.norm_str(exp) for exp in vals)


# ---------- comparison and report ------------------------------------------
def compare_rows():
    """compare.py rows as data: one entry per scored run."""
    out = []
    for name in known_runs():
        results = read_results(name)
        if not results:
            continue
        meta = read_meta(name)
        per = results.get("per_benchmark", {})
        out.append({
            "run_name": name,
            "model": compare.resolve_model(name),
            "config": config_label(name, meta),
            "scores": {b: (per.get(b) or {}).get("acc") for b in SCORE_BENCHES},
            "correct": {b: (per.get(b) or {}).get("correct") for b in SCORE_BENCHES},
            "total": {b: (per.get(b) or {}).get("total") for b in SCORE_BENCHES},
            "times": {b: (per.get(b) or {}).get("time_s") for b in SCORE_BENCHES},
            "overall_acc": (results.get("overall") or {}).get("acc"),
            "time_s": (results.get("overall") or {}).get("time_s"),
            "context_size": meta.get("context_size"),
            "compactions": meta.get("compactions"),
            "seed": meta.get("seed"),
            "notes": meta.get("notes", ""),
        })
    out.sort(key=lambda r: (r["overall_acc"] or 0), reverse=True)
    return out


SCORE_BENCHES = ["MMLU", "GSM8K", "ARC-Chall", "HellaSwag", "MATH",
                 "WinoGrande", "BBH", "MMLU-Pro", "SuperGPQA", "GPQA", "AIME",
                 "HumanEval", "Terminal", "TermHard", "ClassEval", "Polyglot"]
SCORE_LABEL = compare.SHORT  # short labels used by compare.py / report.py


def report_data():
    """report.py content as data: summary rows plus per-run detail blocks."""
    out = []
    for name in known_runs():
        results = read_results(name)
        if not results:
            continue
        meta = read_meta(name)
        detail = []
        for label in SCORE_BENCHES:
            entry = (results.get("per_benchmark") or {}).get(label)
            if not entry:
                continue
            detail.append({"bench": label, "correct": entry.get("correct"),
                           "total": entry.get("total"), "acc": entry.get("acc"),
                           "time_s": entry.get("time_s")})
        out.append({"run_name": name, "model": compare.resolve_model(name),
                    "config": meta.get("model_file") or config_label(name, meta),
                    "detail": detail,
                    "overall": results.get("overall") or {},
                    "meta": meta})
    out.sort(key=lambda r: (r["overall"].get("acc") or 0), reverse=True)
    return out


# ---------- archived runs ---------------------------------------------------
def archived_runs():
    out = []
    for path in sorted(glob.glob(os.path.join(PREV, "runs", "*")), reverse=True):
        if not os.path.isdir(path):
            continue
        name = os.path.basename(path)
        out.append({"run_name": name,
                    "path": os.path.relpath(path, HERE),
                    "scored": os.path.exists(
                        os.path.join(PREV, "results", f"results_{name}.json")),
                    "modified": dt.datetime.fromtimestamp(
                        os.path.getmtime(path)).isoformat(timespec="seconds")})
    out.sort(key=lambda r: r["run_name"])
    return out


def clean_paths(run_name):
    out = [os.path.join(RUNS, run_name),
           os.path.join(RESULTS, f"results_{run_name}.json"),
           os.path.join(META, f"meta_{run_name}.json"),
           os.path.join(HERE, ".stage", run_name)]
    return [p for p in out if os.path.exists(p)]


def models_on_endpoint(endpoint, timeout=15):
    """GET <endpoint>/v1/models; returns ids and the context length per model."""
    import urllib.request
    base = (f"{endpoint['scheme']}://{endpoint['host']}:{endpoint['port']}"
            f"{endpoint['path_prefix']}/v1/models")
    key = resolve_key(endpoint.get("api_key_env", ""), endpoint.get("api_key", ""))
    req = urllib.request.Request(base, headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.load(resp)
    models = []
    for item in data.get("data", []):
        models.append({"id": item.get("id", ""),
                       "context_length": item.get("context_length")
                       or item.get("context_window") or ""})
    models.sort(key=lambda m: m["id"])
    return {"target": base, "models": models}


def resolve_key(api_key_env, api_key, env=None):
    env = env if env is not None else os.environ
    if api_key_env and env.get(api_key_env):
        return env[api_key_env]
    return api_key or "lmstudio"

# ---------- dashboard: per-bench scores and the cumulative answer curve ------
SCORE_KEY_TO_BENCH = {
    "MMLU": "mmlu", "GSM8K": "gsm8k", "ARC-Chall": "arc",
    "HellaSwag": "hellaswag", "MATH": "math", "WinoGrande": "winogrande",
    "BBH": "bbh", "MMLU-Pro": "mmlu_pro", "SuperGPQA": "supergpqa",
    "GPQA": "gpqa", "AIME": "aime", "HumanEval": "humaneval",
    "Terminal": "terminal", "TermHard": "terminal_hard",
    "ClassEval": "classeval", "Polyglot": "polyglot",
}
BENCH_TO_SCORE_KEY = {v: k for k, v in SCORE_KEY_TO_BENCH.items()}


def _walk_answers(run_name, results=None):
    """Per-question correctness over the fixed sample order.

    HumanEval is skipped (needs code execution). ClassEval/Polyglot tasks get
    progress points when their `.done` marker appears; their correctness is not
    known until score.py runs, so those points keep the last graded accuracy and
    are reported as pending instead of deflating the curve."""
    run_dir = os.path.join(RUNS, run_name)
    answers_path = os.path.join(run_dir, "answers.json")
    if results is None:
        results = read_results(run_name)
    fresh_results = _results_fresh(run_name, run_dir, results)
    answers = _json(answers_path) if os.path.exists(answers_path) else {}
    points = []
    benches_out = []
    answered_total = 0
    graded_answered = 0
    correct_total = 0
    pending_total = 0
    for key, label, short in BENCHES:
        if key == "humaneval":
            continue
        questions = _load_bench_file("questions", key)
        truth = {str(t["id"]): t for t in _load_bench_file("truth", key)}
        start_n = answered_total + 1
        bench_answered = 0
        bench_correct = 0
        if key in CODE_BENCHES:
            if fresh_results:
                entry = (results.get("per_benchmark") or {}).get(
                    BENCH_TO_SCORE_KEY.get(key)) or {}
                count = entry.get("answered")
                bench_answered = min(len(questions), int(count)) if count is not None else 0
            else:
                tasks_dir = os.path.join(run_dir, key, "tasks")
                bench_answered = min(len(questions), len(glob.glob(
                    os.path.join(tasks_dir, "*", ".done")))) if os.path.isdir(tasks_dir) else 0
            for _ in range(bench_answered):
                answered_total += 1
                acc = (round(100.0 * correct_total / graded_answered, 2)
                       if graded_answered else 0.0)
                points.append([answered_total, acc])
            if bench_answered:
                pending_total += bench_answered
                benches_out.append({
                    "bench": key, "label": label, "short": short,
                    "start": start_n, "end": answered_total,
                    "answered": bench_answered, "total": len(questions),
                    "correct": None, "acc": None, "pending": True})
            continue
        if key in AGENT_BENCHES:
            bench_dir = os.path.join(run_dir, key)
            try:
                present = set(os.listdir(bench_dir))
            except OSError:
                present = set()
            for item in questions:
                task = item.get("sandbox", "")
                fname = f"{task}.txt"
                if fname not in present:
                    continue
                path = os.path.join(bench_dir, fname)
                with open(path, encoding="utf-8") as f:
                    mine = f.read().strip()
                expected = str(truth.get(str(item["id"]), {}).get("answer", ""))
                ok = bool(mine) and _equal(agent=True, mine=mine, expected=expected)
                bench_answered += 1
                bench_correct += 1 if ok else 0
                answered_total += 1
                graded_answered += 1
                correct_total += 1 if ok else 0
                points.append([answered_total, round(
                    100.0 * correct_total / graded_answered, 2)])
        else:
            bench_answers = _answers_by_id(answers.get(key, {}) or {},
                                           [q["id"] for q in questions])
            for item in questions:
                qid = str(item["id"])
                mine = bench_answers.get(qid, bench_answers.get(item["id"]))
                if mine is None:
                    continue
                titem = truth.get(qid, {})
                if titem.get("invalid"):
                    continue
                expected = titem.get("answer")
                ok = _equal(bench=key, mine=mine, expected=expected,
                            accept=titem.get("accept"), question=item.get("question", ""))
                bench_answered += 1
                bench_correct += 1 if ok else 0
                answered_total += 1
                graded_answered += 1
                correct_total += 1 if ok else 0
                points.append([answered_total, round(
                    100.0 * correct_total / graded_answered, 2)])
        if bench_answered:
            benches_out.append({
                "bench": key, "label": label, "short": short,
                "start": start_n, "end": answered_total,
                "answered": bench_answered, "total": len(questions),
                "correct": bench_correct,
                "acc": round(100.0 * bench_correct / bench_answered, 2)})
    return {"points": points, "benches": benches_out,
            "answered": answered_total, "graded_answered": graded_answered,
            "correct": correct_total, "pending": pending_total}


_CURVE_CACHE = {}
_WALK_CACHE = {}


def _curve_stamp(run_name):
    run_dir = os.path.join(RUNS, run_name)
    answers_sig = _path_sig(os.path.join(run_dir, "answers.json"))
    results_sig = _path_sig(os.path.join(RESULTS, f"results_{run_name}.json"))
    parts = [RUNS, run_dir, answers_sig,
             _path_sig(os.path.join(run_dir, "solutions.py")), results_sig]
    results_fresh = bool(results_sig) and (
        not answers_sig or answers_sig[0] <= results_sig[0])
    for bench in sorted(AGENT_BENCHES):
        bench_dir = os.path.join(run_dir, bench)
        try:
            count = sum(1 for name in os.listdir(bench_dir) if name.endswith(".txt"))
        except OSError:
            count = 0
        parts.append((bench, count, _dir_mtime_ns(bench_dir)))
    for bench in sorted(CODE_BENCHES):
        if results_fresh:
            parts.append((bench, "results"))
        else:
            tasks_dir = os.path.join(run_dir, bench, "tasks")
            count = len(glob.glob(os.path.join(tasks_dir, "*", ".done"))) \
                if os.path.isdir(tasks_dir) else 0
            parts.append((bench, count))
    return tuple(parts)


def _walk_answers_cached(run_name, results=None, stamp=None):
    key = (RUNS, run_name)
    stamp = stamp if stamp is not None else _curve_stamp(run_name)
    cached = _WALK_CACHE.get(key)
    if cached and cached[0] == stamp:
        return cached[1]
    walked = _walk_answers(run_name, results=results)
    _WALK_CACHE[key] = (stamp, walked)
    return walked


def curve_data(run_name):
    """Cumulative accuracy % after every answered question, in sample order.

    Cached on the answers' size/mtime so the live dashboard can poll it cheaply."""
    stamp = _curve_stamp(run_name)
    key = (RUNS, run_name)
    cached = _CURVE_CACHE.get(key)
    if cached and cached[0] == stamp:
        return cached[1]
    walked = _walk_answers_cached(run_name, stamp=stamp)
    answered, graded = walked["answered"], walked["graded_answered"]
    correct = walked["correct"]
    data = {"run_name": run_name, "points": walked["points"],
            "benches": walked["benches"],
            "answered": answered, "graded_answered": graded,
            "correct": correct, "pending": walked["pending"],
            "overall_acc": round(100.0 * correct / graded, 1) if graded else None,
            "excluded": ["humaneval"],
            "pending_benches": ["classeval", "polyglot"]}
    _CURVE_CACHE[key] = (stamp, data)
    return data


def run_bench_scores(run_name, walked=None):
    """Per-bench accuracy for bars: results_<RUN>.json first, else the answers."""
    results = read_results(run_name)
    out = {}
    per = (results or {}).get("per_benchmark") or {}
    for label, key in SCORE_KEY_TO_BENCH.items():
        entry = per.get(label)
        if entry:
            out[key] = {"correct": entry.get("correct"), "total": entry.get("total"),
                        "acc": entry.get("acc"), "source": "results"}
    missing = [k for k in BENCH_KEYS if k not in out and k != "humaneval"
               and k not in CODE_BENCHES]
    if missing:
        if walked is None:
            walked = _walk_answers_cached(run_name)
        for bench in walked["benches"]:
            if bench["bench"] in out or bench.get("pending"):
                continue
            out[bench["bench"]] = {"correct": bench["correct"],
                                   "total": bench["total"],
                                   "answered": bench["answered"],
                                   "acc": bench["acc"], "source": "answers",
                                   "partial": bench["answered"] < bench["total"]}
    return out


_COMPACTION_CACHE = {}
_COMPACTION_PATTERN = b'"type":"compaction_start"'


def live_compactions(run_name):
    """Count compaction_start events across pi_stream logs, reading only appended bytes."""
    run_dir = os.path.join(RUNS, run_name)
    try:
        names = sorted(os.listdir(run_dir))
    except OSError:
        return 0
    total = 0
    for name in names:
        if not (name.startswith("pi_stream_") and name.endswith(".jsonl")):
            continue
        path = os.path.join(run_dir, name)
        key = (RUNS, run_name, name)
        try:
            size = os.path.getsize(path)
        except OSError:
            continue
        offset, count, tail = _COMPACTION_CACHE.get(key, (0, 0, b""))
        if size < offset:
            offset, count, tail = 0, 0, b""
        if size > offset:
            try:
                with open(path, "rb") as f:
                    f.seek(offset)
                    chunk = f.read()
            except OSError:
                continue
            had = len(tail)
            data = tail + chunk
            hits = 0
            pos = 0
            while True:
                pos = data.find(_COMPACTION_PATTERN, pos)
                if pos < 0:
                    break
                if pos + len(_COMPACTION_PATTERN) > had:
                    hits += 1
                pos += len(_COMPACTION_PATTERN)
            count += hits
            tail = data[-64:]
            offset = max(offset, size)
            _COMPACTION_CACHE[key] = (offset, count, tail)
        total += count
    return total


def dashboard_candidates():
    """Runs worth offering in the chart picker: scored, or holding some answers."""
    out = []
    for entry in list_runs():
        if not entry["scored"] and not entry["answered"]:
            continue
        out.append({"run_name": entry["run_name"], "config": entry["config"],
                    "model": entry["model"], "status": entry["status"],
                    "scored": entry["scored"], "answered": entry["answered"],
                    "total": entry["total"], "overall_acc": entry["overall_acc"],
                    "created": entry["created"]})
    out.sort(key=lambda c: (c["scored"], c["overall_acc"] or -1, c["created"] or ""),
             reverse=True)
    return out


def dashboard_runs(names=None):
    """Bar-chart data for the selected runs (config label, overall and per bench)."""
    known = set(known_runs())
    out = []
    for name in [n for n in (names or []) if n in known]:
        results = read_results(name)
        walked = None
        if not results:
            walked = _walk_answers_cached(name, results=results)
        scores = run_bench_scores(name, walked=walked)
        meta = read_meta(name)
        overall = (results or {}).get("overall") or {}
        overall_acc = overall.get("acc")
        if overall_acc is None:
            if walked is None:
                walked = _walk_answers_cached(name, results=results)
            graded = walked.get("graded_answered", walked["answered"])
            overall_acc = (round(100.0 * walked["correct"] / graded, 1)
                           if graded else None)
        if walked is not None:
            counts = {key: 0 for key in BENCH_KEYS}
            for bench in walked["benches"]:
                counts[bench["bench"]] = bench["answered"]
            from_results = _results_answered(results) if _results_fresh(
                name, os.path.join(RUNS, name), results) else {}
            counts["humaneval"] = from_results.get(
                "humaneval", _humaneval_count(os.path.join(RUNS, name)))
            progress = _progress_from_counts(name, counts)
        else:
            progress = run_progress(name, results=results)
        out.append({
            "run_name": name, "config": config_label(name, meta),
            "model": compare.resolve_model(name), "status": progress["status"],
            "scored": bool(results), "overall_acc": overall_acc,
            "benches": scores,
        })
    return out
