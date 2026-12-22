#!/usr/bin/env python3
"""pi --mode json event stream -> human-readable progress lines (host side).
Aborts the run (docker kill) on a repetition loop or a dead stream and records a
timeout answer for the blocked question so the rest of the benchmark continues."""
import json
import os
import re
import select
import subprocess
import sys
import time

LOOP_LIMIT = 10       # same tool call OR assistant text this many times in a row
THINK_LOOP_LEN = 1000 # repeated thinking suffix length that counts as a loop
THINK_LOOP_PERIOD = 64
IDLE_LIMIT = 8 * 60   # no stream event for this many seconds
TEXT_BENCHES = ("mmlu", "gsm8k", "arc", "hellaswag", "math", "winogrande", "bbh", "mmlu_pro", "supergpqa", "gpqa", "aime")
CODE_BENCHES = ("classeval", "polyglot")
TIMEOUT_ANSWER = "__BENCH_TIMEOUT__"


def repeating_period(text, min_len=THINK_LOOP_LEN, max_period=THINK_LOOP_PERIOD):
    """Return the period of a periodic suffix of text, or None."""
    if len(text) < min_len:
        return None
    tail = text[-min_len:]
    for p in range(1, max_period + 1):
        if p * LOOP_LIMIT > min_len:
            break
        unit = tail[-p:]
        if not unit.strip():
            continue
        if all(tail[i] == tail[i - p] for i in range(p, len(tail))):
            return p
    return None


def tool_key(e):
    """Identity of one tool call: command for bash, path/args for everything else."""
    tool = str(e.get("toolName") or "")
    args = e.get("args") or {}
    if tool == "bash":
        detail = str(args.get("command") or "")
    else:
        detail = json.dumps(args, sort_keys=True, default=str)
    return tool, detail


def render(e):
    t = e.get("type")
    if t == "tool_execution_start":
        a = e.get("args") or {}
        detail = str(a.get("command") or a.get("path") or "")
        return f"-> {e.get('toolName')}: {detail}"
    if t == "message_end":
        m = e.get("message") or {}
        if m.get("role") == "assistant":
            txt = "".join(
                c.get("text", "") for c in m.get("content", [])
                if isinstance(c, dict) and c.get("type") == "text"
            )
            if txt.strip():
                return txt.strip()   # full text, newlines kept: one batch result per line
    if t == "tool_execution_end" and e.get("isError"):
        return f"!! {e.get('toolName')} failed"
    if t == "agent_end":
        return "=== agent finished ==="
    return None


def _load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def _write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


def _read_text(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return ""


def record_timeout(run_dir, bench, qid, reason):
    path = os.path.join(run_dir, f".timeouts_{bench}.json")
    data = _load_json(path, [])
    if not isinstance(data, list):
        data = []
    data.append({"id": str(qid), "reason": reason, "at": round(time.time(), 1)})
    _write_json(path, data)


def extract_show_ids(text):
    ids = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if isinstance(obj, dict) and "id" in obj:
            ids.append(str(obj["id"]))
    return ids


def extract_sandbox(text, bench):
    match = re.search(r"/tasks/(terminal_sandboxes(?:_hard)?)/([A-Za-z0-9_]+)", text)
    if match:
        root, sandbox = match.group(1), match.group(2)
        if bench in ("terminal", "terminal_hard"):
            want = "terminal_sandboxes" + ("_hard" if bench == "terminal_hard" else "")
            if root != want:
                return None
        return sandbox
    if bench in CODE_BENCHES:
        m = re.search(r"/work/(classeval|polyglot)/tasks/([A-Za-z0-9_.-]+)", text)
        if m and m.group(1) == bench:
            return m.group(2)
    return None


def inject_timeout(bench, batch_ids, reason, run_dir, bench_dir, stage=None, last_sandbox=None):
    """Record a wrong placeholder answer for one blocked question; return its id or None."""
    if not bench or not run_dir or not bench_dir:
        return None
    batch_ids = [str(x) for x in (batch_ids or [])]
    qpath = os.path.join(bench_dir, "questions", f"questions_{bench}.json")
    questions = _load_json(qpath, None)
    if questions is None:
        return None
    os.makedirs(run_dir, exist_ok=True)

    if bench in TEXT_BENCHES:
        ans_path = os.path.join(run_dir, "answers.json")
        data = _load_json(ans_path, {})
        if not isinstance(data, dict):
            data = {}
        current = data.get(bench)
        if not isinstance(current, dict):
            current = {}
            data[bench] = current
        qids = [str(q["id"]) for q in questions]
        candidates = [qid for qid in batch_ids if qid not in current]
        if not batch_ids:
            candidates = [qid for qid in qids if qid not in current]
        if not candidates:
            return None
        qid = candidates[0]
        current[qid] = TIMEOUT_ANSWER
        _write_json(ans_path, data)
        record_timeout(run_dir, bench, qid, reason)
        try:
            os.remove(os.path.join(run_dir, f".loop_{bench}"))
        except FileNotFoundError:
            pass
        return qid

    if bench == "humaneval":
        sol_path = os.path.join(run_dir, "solutions.py")
        sol = _read_text(sol_path)
        candidates = []
        for q in questions:
            qid = str(q["id"])
            if batch_ids and qid not in batch_ids:
                continue
            names = re.findall(r"^def (\w+)\(", q.get("prompt", ""), re.M)
            if not names:
                continue
            ep = names[-1]
            if not re.search(rf"^def {re.escape(ep)}\(", sol, re.M):
                candidates.append((qid, ep))
        if not candidates:
            return None
        qid, entry_point = candidates[0]
        if sol and not sol.endswith("\n"):
            sol += "\n"
        sol += f"\n\ndef {entry_point}(*args, **kwargs):\n    raise TimeoutError('bench timeout')\n"
        with open(sol_path, "w", encoding="utf-8") as f:
            f.write(sol)
        record_timeout(run_dir, bench, qid, reason)
        try:
            os.remove(os.path.join(run_dir, f".loop_{bench}"))
        except FileNotFoundError:
            pass
        return qid

    if bench in CODE_BENCHES:
        tasks_root = os.path.join(run_dir, bench, "tasks")
        qids = [str(q["id"]) for q in questions]
        missing = [qid for qid in qids
                   if not os.path.exists(os.path.join(tasks_root, qid, ".done"))]
        if not missing:
            return None
        qid = last_sandbox if last_sandbox in missing else missing[0]
        tdir = os.path.join(tasks_root, qid)
        if os.path.isdir(tdir):
            with open(os.path.join(tdir, ".done"), "w", encoding="utf-8") as f:
                f.write("")
        else:
            return None
        record_timeout(run_dir, bench, qid, reason)
        try:
            os.remove(os.path.join(run_dir, f".loop_{bench}"))
        except FileNotFoundError:
            pass
        return qid

    if bench in ("terminal", "terminal_hard"):
        out_dir = os.path.join(run_dir, bench)
        os.makedirs(out_dir, exist_ok=True)
        missing = []
        for q in questions:
            sandbox = q.get("sandbox") or str(q["id"]).split("/", 1)[-1]
            if not os.path.exists(os.path.join(out_dir, f"{sandbox}.txt")):
                missing.append(sandbox)
        if not missing:
            return None
        sandbox = last_sandbox if last_sandbox in missing else missing[0]
        with open(os.path.join(out_dir, f"{sandbox}.txt"), "w", encoding="utf-8") as f:
            f.write(TIMEOUT_ANSWER + "\n")
        if stage:
            root = "terminal_sandboxes" + ("_hard" if bench == "terminal_hard" else "")
            task_dir = os.path.join(stage, bench, "tasks", root, sandbox)
            if os.path.isdir(task_dir):
                with open(os.path.join(task_dir, "out.txt"), "w", encoding="utf-8") as f:
                    f.write(TIMEOUT_ANSWER + "\n")
        record_timeout(run_dir, bench, sandbox, reason)
        try:
            os.remove(os.path.join(run_dir, f".loop_{bench}"))
        except FileNotFoundError:
            pass
        return sandbox
    return None


def kill(name, reason, run_name=None, bench=None, run_dir=None, bench_dir=None,
         stage=None, batch_ids=None, last_sandbox=None):
    print(f"!! {reason} — killing container {name}", flush=True)
    try:
        subprocess.run(["docker", "kill", name], timeout=30, capture_output=True)
    except Exception as ex:
        print(f"!! docker kill failed: {ex}", flush=True)
    if not (run_name and bench):
        return None
    if run_dir is None:
        run_dir = os.path.join(".", "runs", run_name)
    if bench_dir is None:
        bench_dir = "."
    qid = inject_timeout(bench, batch_ids, reason, run_dir, bench_dir,
                         stage=stage, last_sandbox=last_sandbox)
    if qid:
        print(f"   timed out {bench}/{qid}; remaining questions continue on the next attempt", flush=True)
        return qid
    if reason.startswith("LOOP"):
        marker = os.path.join(run_dir, f".loop_{bench}")
        try:
            os.makedirs(os.path.dirname(marker), exist_ok=True)
            with open(marker, "w", encoding="utf-8") as f:
                f.write(reason + "\n")
        except Exception:
            pass
    return None


def tool_result_text(e):
    result = e.get("result")
    if not isinstance(result, dict):
        return ""
    structured = result.get("structuredContent")
    if isinstance(structured, dict) and isinstance(structured.get("output"), str):
        return structured["output"]
    content = result.get("content")
    if isinstance(content, list):
        return "\n".join(str(c.get("text") or "") for c in content if isinstance(c, dict))
    return ""


def main(name, run_name=None, bench=None, run_dir=None, bench_dir=None, stage=None):
    last_cmd = None
    last_text = None
    cmd_repeats = 0
    text_repeats = 0
    think_tail = ""
    batch_ids = []
    pending_show = False
    last_sandbox = None
    last_event = time.monotonic()
    while True:
        ready, _, _ = select.select([sys.stdin], [], [], 30)
        if not ready:
            if time.monotonic() - last_event > IDLE_LIMIT:
                killer = kill(name, f"NO STREAM for {IDLE_LIMIT // 60}m", run_name, bench,
                              run_dir, bench_dir, stage, batch_ids, last_sandbox)
                return 1 if killer is not None else 1
            continue
        line = sys.stdin.readline()
        if not line:
            break
        last_event = time.monotonic()
        try:
            e = json.loads(line)
        except ValueError:
            continue
        etype = e.get("type")
        if etype == "message_start":
            think_tail = ""
        elif etype == "message_update":
            ev = e.get("assistantMessageEvent") or {}
            if ev.get("type") == "thinking_delta":
                delta = str(ev.get("delta") or "")
                if delta:
                    think_tail = (think_tail + delta)[-(THINK_LOOP_LEN * 2):]
                    period = repeating_period(think_tail)
                    if period:
                        kill(name, f"LOOP: thinking repeated cycle of {period} chars", run_name, bench,
                             run_dir, bench_dir, stage, batch_ids, last_sandbox)
                        return 1
        elif etype == "tool_execution_start":
            args = e.get("args") or {}
            raw_args = json.dumps(args, sort_keys=True, default=str)
            sandbox = extract_sandbox(raw_args, bench)
            if sandbox:
                last_sandbox = sandbox
            if "_show_batch.py" in raw_args:
                pending_show = True
            key = tool_key(e)
            if key == last_cmd:
                cmd_repeats += 1
            else:
                cmd_repeats = 1
                last_cmd = key
            if cmd_repeats >= LOOP_LIMIT:
                kill(name, f"LOOP: same {key[0] or 'tool'} call repeated {cmd_repeats}x: {key[1][:80]}",
                     run_name, bench, run_dir, bench_dir, stage, batch_ids, last_sandbox)
                return 1
            text_repeats = 0
        elif etype == "tool_execution_end":
            text = tool_result_text(e)
            sandbox = extract_sandbox(text, bench)
            if sandbox:
                last_sandbox = sandbox
            if pending_show:
                ids = extract_show_ids(text)
                if ids:
                    batch_ids = ids
                pending_show = False
        elif etype == "message_end" and (e.get("message") or {}).get("role") == "assistant":
            txt = "".join(
                c.get("text", "") for c in (e.get("message") or {}).get("content", [])
                if isinstance(c, dict) and c.get("type") == "text"
            ).strip()
            if txt:
                if txt == last_text:
                    text_repeats += 1
                else:
                    text_repeats = 1
                    last_text = txt
                if text_repeats >= LOOP_LIMIT:
                    kill(name, f"LOOP: same assistant text repeated {text_repeats}x", run_name, bench,
                         run_dir, bench_dir, stage, batch_ids, last_sandbox)
                    return 1
            else:
                text_repeats = 0
        out = render(e)
        if out:
            print(out, flush=True)
    return 0


def main_cli(argv):
    if "--selftest" in argv:
        sample = [
            {"type": "tool_execution_start", "toolName": "bash", "args": {"command": "ls -la\npwd"}},
            {"type": "message_end", "message": {"role": "assistant", "content": [{"type": "text", "text": "Reading batch 1."}]}},
            {"type": "tool_execution_end", "toolName": "bash", "isError": True},
            {"type": "agent_end"},
        ]
        lines = [render(e) for e in sample]
        assert lines == ["-> bash: ls -la\npwd", "Reading batch 1.", "!! bash failed", "=== agent finished ==="], lines
        reads = [tool_key({"toolName": "read", "args": {"path": f"/tasks/x{i}/task.md"}}) for i in range(10)]
        assert len(set(reads)) == 10, "distinct read calls must not look like a loop"
        assert tool_key({"toolName": "bash", "args": {"command": "pwd"}}) == ("bash", "pwd")
        assert repeating_period(" t= -?" * 200) == 6
        assert repeating_period("a" * 1200) == 1
        assert repeating_period("".join(f"{i:x}," for i in range(300))) is None
        assert repeating_period("abc" * 10) is None
        assert extract_show_ids('x\n{"id": 7, "question": "q"}\n{"id": "8"}\n') == ["7", "8"]
        assert extract_sandbox("cd /tasks/terminal_sandboxes_hard/join_vip_revenue", "terminal_hard") == "join_vip_revenue"
        assert extract_sandbox("cd /tasks/terminal_sandboxes_hard/join_vip_revenue", "terminal") is None
        assert extract_sandbox("cat /work/polyglot/tasks/js_transpose/transpose.js", "polyglot") == "js_transpose"
        print("selftest ok")
        return 0

    if "--inject-timeout" in argv:
        opts = {}
        keys = ("--bench", "--run-dir", "--bench-dir", "--stage", "--reason")
        i = 0
        while i < len(argv):
            if argv[i] in keys and i + 1 < len(argv):
                opts[argv[i]] = argv[i + 1]
                i += 2
            else:
                i += 1
        qid = inject_timeout(opts.get("--bench"), [], opts.get("--reason", "timeout"),
                             opts.get("--run-dir"), opts.get("--bench-dir"),
                             stage=opts.get("--stage"))
        if qid:
            print(qid)
            return 0
        return 1

    name = None
    run_name = None
    bench = None
    run_dir = None
    bench_dir = None
    stage = None
    i = 0
    while i < len(argv):
        key = argv[i]
        if key in ("--name", "--run-name", "--bench", "--run-dir", "--bench-dir", "--stage") and i + 1 < len(argv):
            val = argv[i + 1]
            if key == "--name": name = val
            elif key == "--run-name": run_name = val
            elif key == "--bench": bench = val
            elif key == "--run-dir": run_dir = val
            elif key == "--bench-dir": bench_dir = val
            elif key == "--stage": stage = val
            i += 2
        else:
            i += 1
    return main(name, run_name, bench, run_dir, bench_dir, stage)


if __name__ == "__main__":
    sys.exit(main_cli(sys.argv[1:]))
