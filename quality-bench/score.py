"""PHASE 3 — deterministic scoring of recorded benchmark answers.
Reads runs/<RUN_NAME>/ artifacts and truth_*.json; never exposed to the model."""
import glob
import importlib.util
import inspect
import json
import math
import os
import re
import subprocess
import sys
import tempfile
import typing
import codebench

OUT = os.path.dirname(os.path.abspath(__file__))

def load(name):
    with open(os.path.join(OUT, "truth", name)) as f:
        return json.load(f)

def load_timeouts(run_dir, bench):
    path = os.path.join(run_dir, f".timeouts_{bench}.json")
    try:
        with open(path) as f:
            data = json.load(f)
    except Exception:
        return []
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and isinstance(data.get("timeouts"), list):
        return data["timeouts"]
    return []

# ---------- numeric helpers ----------
def _frac_to_num(s):
    s = s.strip()
    m = re.match(r"^\\\\frac\{([^}]*)\}\{([^}]*)\}$", s)
    if m:
        try:
            return float(m.group(1)) / float(m.group(2))
        except Exception:
            return None
    return None

def to_number(s):
    """Best-effort numeric parse of a math answer string."""
    if s is None:
        return None
    s = str(s).strip().replace("$", "").replace(",", "").replace(" ", "")
    s = s.replace("\\%", "%").replace("\\times", "*").replace("\\cdot", "*")
    s = s.replace("\\pi", "3.141592653589793")
    f = _frac_to_num(s)
    if f is not None:
        return f
    # handle a/b
    if re.fullmatch(r"-?\d+/\d+", s):
        a, b = s.split("/")
        try:
            return float(a) / float(b)
        except Exception:
            return None
    try:
        return float(s)
    except Exception:
        return None

def norm_str(s):
    return str(s).strip().lower().replace(" ", "")

# ---------- MATH answer equivalence (LaTeX-aware, dependency-free) ----------
# The old scorer only understood plain decimals/fractions, so correct answers like
# "1/4" vs truth "\frac{1}{4}", "98" vs "98\%", "(x+1)(3x+7)" vs "(3x+7)(x+1)"
# scored wrong. These helpers normalize LaTeX-ish answers and compare them
# structurally (numbers / tuples / matrices / symbolic expressions).

_MATH_FUNCS = {"sqrt", "log", "ln", "exp", "abs", "sin", "cos", "tan",
               "arcsin", "arccos", "arctan", "floor", "ceil"}
_TOKEN_RE = re.compile(r"\d+\.\d*|\d+|[A-Za-z_][A-Za-z_0-9]*|\*\*|[()+\-*/]|\S")


def _take_arg(s, i):
    """One argument after \\frac/\\sqrt: a {..} group or a single token."""
    while i < len(s) and s[i] == " ":
        i += 1
    if i < len(s) and s[i] == "{":
        depth = 0; start = i
        while i < len(s):
            if s[i] == "{": depth += 1
            elif s[i] == "}":
                depth -= 1
                if depth == 0:
                    return s[start + 1:i], i + 1
            i += 1
        return s[start + 1:], len(s)
    if i < len(s):
        return s[i], i + 1
    return "", i


def _norm_math(s):
    """LaTeX-ish answer -> comparable infix-ish string (lowercase, no spaces)."""
    s = str(s).strip()
    s = s.replace("$", "")
    s = re.sub(r"\\left|\\right|\\!|\\,|\\;|\\:", "", s)
    s = s.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    s = re.sub(r"\^\s*\{?\s*\\circ\s*\}?", "", s)          # degree marks
    s = s.replace("\\%", "%").replace("\\times", "*").replace("\\cdot", "*")
    s = s.replace("\\pi", " pi ")
    s = s.replace("\\theta", " theta ")
    s = re.sub(r"\\infty", " inf ", s)
    s = s.replace("∞", " inf ")
    s = re.sub(r"\b(?:infinity|infty|oo|inf)\b", " inf ", s, flags=re.I)
    s = re.sub(r"\\cup\b", " ∪ ", s)
    s = s.replace("∪", " ∪ ")
    s = re.sub(r"\bunion\b", " ∪ ", s, flags=re.I)
    s = re.sub(r"(?<=[\)\]])\s*[uU]\s*(?=[\(\[])", " ∪ ", s)

    def pm_repl(m):
        body = m.group(2)
        rows = [r.strip() for r in re.split(r"\\\\", body) if r.strip()]
        out = []
        for r in rows:
            cells = [_norm_math(c.strip()) for c in r.split("&")]
            out.append("[" + ",".join(cells) + "]")
        return "[" + ",".join(out) + "]"

    s = re.sub(r"\\begin\{(pmatrix|bmatrix|vmatrix)\}(.*?)\\end\{\1\}",
               pm_repl, s, flags=re.S)
    s = re.sub(r"\\ ", " ", s)   # AFTER matrices: would eat the "\\" row sep

    while "\\frac" in s:                                    # nested fracs safe
        i = s.index("\\frac"); j = i + 5
        a, j = _take_arg(s, j)
        b, j = _take_arg(s, j)
        s = s[:i] + "(" + _norm_math(a) + ")/(" + _norm_math(b) + ")" + s[j:]
    while "\\sqrt" in s:
        i = s.index("\\sqrt"); j = i + 5
        a, j = _take_arg(s, j)
        s = s[:i] + "sqrt(" + _norm_math(a) + ")" + s[j:]

    if re.fullmatch(r"[0-9]+(\{,\}[0-9]{3})+", s):         # 1{,}008{,}016
        s = s.replace("{,}", "")
    else:
        s = s.replace("{,}", ",")
    s = re.sub(r"\\(log|ln|exp|arcsin|arccos|arctan|sin|cos|tan)\b", r"\1", s)
    s = s.replace("%", "")
    s = s.replace("{", "").replace("}", "")
    s = s.replace("^", "**")
    s = re.sub(r"(?<![A-Za-z])(tan|sin|cos|log|ln|exp|sqrt)\s*\(\s*([A-Za-z0-9.]+)\s*\)", r"\1 \2", s)
    s = _strip_simple_parens(s)
    s = re.sub(r"(?<![\d.])0+(?=\d)", "", s)
    return re.sub(r"\s+", "", s).lower()


def _strip_simple_parens(s):
    """Unwrap groups like (5)/(sqrt(2)); keep groups whose content carries a
    top-level operator or comma ((4-x), (-1,0), (1,-2), intervals)."""
    changed = True
    while changed:
        changed = False
        out = []
        i = 0
        while i < len(s):
            if s[i] == "(":
                depth = 0; start = i
                while i < len(s):
                    if s[i] == "(":
                        depth += 1
                    elif s[i] == ")":
                        depth -= 1
                        if depth == 0:
                            break
                    i += 1
                inner = s[start + 1:i]
                d = 0
                simple = bool(inner) and not any(
                    d == 0 and ch in "+-*/," for ch in inner)
                # keep function-call parens: sqrt(2) must not become sqrt2
                prev = s[start - 1] if start > 0 else ""
                call = prev.isalnum() or prev == "_"
                if simple and i < len(s) and not call:
                    out.append(inner)
                    changed = True
                else:
                    out.append(s[start:i + 1])
                i += 1
            else:
                out.append(s[i])
                i += 1
        s = "".join(out)
    return s


def _tokenize(s):
    toks = _TOKEN_RE.findall(s)
    out = []
    for t in toks:
        if out:
            p = out[-1]
            # implicit multiplication: number/letter/')' before number/letter/'('
            # (function names like 'sqrt(' and list brackets '],[' exempt)
            pe = p[-1] if p else ""
            ts = t[0] if t else ""
            if (pe.isalnum() or pe in ")_") and (ts.isalnum() or ts in "(_") \
                    and p.lower() not in _MATH_FUNCS and "[" not in (pe, ts) \
                    and p not in ("+", "-", "*", "/", "**"):
                out.append("*")
        out.append(t)
    return out


def _split_top(toks, ops):
    parts = [[]]; depth = 0
    for t in toks:
        if t in ("(", "["):
            depth += 1
        elif t in (")", "]"):
            depth -= 1
        if depth == 0 and t in ops and parts[-1]:
            parts.append([])
        else:
            parts[-1].append(t)
    return [p for p in parts if p]


def _canon(toks):
    """Commutative canonical form: top-level +/- -> sorted signed terms;
    inside a term, top-level '*' -> sorted factors (terms are the outer layer)."""
    # 1) split top-level +/- into signed terms
    raw = []; cur = []; depth = 0; sign = 1
    for t in toks:
        if t in ("(", "["):
            depth += 1
        elif t in (")", "]"):
            depth -= 1
        elif t in ("+", "-") and depth == 0:
            if cur:
                raw.append((sign, cur))
                cur = []
            sign = 1 if t == "+" else -1
            continue
        cur.append(t)
    if cur:
        raw.append((sign, cur))
    if len(raw) > 1:
        terms = sorted(((sg, _canon(c)) for sg, c in raw), key=lambda st: st[1])
        out = []
        for i, (sg, c) in enumerate(terms):
            if i == 0:
                out.append(("-" if sg < 0 else "") + c)
            else:
                out.append(("+" if sg > 0 else "-") + c)
        return "".join(out)
    # 2) single term: split top-level '*' into factors, sort
    facs = _split_top(toks, {"*"})
    if len(facs) > 1:
        return "*".join(sorted(_canon(f) for f in facs))
    return "".join(toks)


def _eval_num(toks):
    ns = {"sqrt": math.sqrt, "log": math.log, "ln": math.log, "exp": math.exp,
          "abs": abs, "pi": math.pi, "e": math.e, "inf": math.inf,
          "sin": math.sin, "cos": math.cos, "tan": math.tan}
    try:
        return float(eval("".join(toks), {"__builtins__": {}}, ns))
    except Exception:
        return None


def _unwrap(s):
    """Strip one matched layer of outer ()/[] — only when the opening bracket's
    match is the LAST char ('(a),(b)' stays; '(a)' -> 'a')."""
    while len(s) >= 2 and ((s[0] == "(" and s[-1] == ")") or (s[0] == "[" and s[-1] == "]")):
        depth = 0; close = -1
        for i, ch in enumerate(s):
            if ch in "([":
                depth += 1
            elif ch in ")]":
                depth -= 1
                if depth == 0:
                    close = i
                    break
        if close != len(s) - 1:
            break
        s = s[1:-1].strip()
    return s


def _seq(s):
    """Split into top-level comma-separated parts; None when it is a scalar."""
    s = _unwrap(s)
    parts = []; cur = []; depth = 0
    for ch in s:
        if ch in "([": depth += 1
        elif ch in ")]": depth -= 1
        if ch == "," and depth == 0:
            parts.append("".join(cur)); cur = []; continue
        cur.append(ch)
    parts.append("".join(cur))
    if len(parts) < 2:
        return None
    return [p.strip() for p in parts]


def math_equal(my, g):
    """True when two MATH answers denote the same value/structure."""
    if my is None or g is None:
        return False
    a, b = _norm_math(my), _norm_math(g)
    if not a or not b:
        return False
    a, b = _unwrap(a), _unwrap(b)   # '(5)'->'5', '[x]'->'x', '(a,b)'->'a,b'
    if a == b:
        return True
    sa, sb = _seq(a), _seq(b)
    if sa is not None or sb is not None:
        if sa is None or sb is None or len(sa) != len(sb):
            return False
        return all(math_equal(x, y) for x, y in zip(sa, sb))
    ta, tb = _tokenize(a), _tokenize(b)
    na, nb = _eval_num(ta), _eval_num(tb)
    if na is not None and nb is not None:
        if abs(na - nb) > 1e-6 * max(1.0, abs(na), abs(nb)):
            return False
        # integer answers must not differ by a whole unit via loose tolerance
        if (abs(na - round(na)) < 1e-3 and abs(nb - round(nb)) < 1e-3
                and abs(na - nb) >= 0.5):
            return False
        return True
    return _canon(ta) == _canon(tb)


def accepted_values(t, key="answer"):
    """Expected answer plus optional audit-approved alternatives in `accept`."""
    vals = [t.get(key)]
    extra = t.get("accept")
    if isinstance(extra, (list, tuple)):
        vals.extend(extra)
    return [v for v in vals if v is not None]


def _math_choice_map(question):
    """Extract (A)..(E) answer choices embedded in a MATH problem statement."""
    if not question:
        return {}
    clean = re.sub(r"\\textbf\{([^{}]*)\}", r"\1", str(question))
    marks = list(re.finditer(r"\(([A-E])\)\s*(?:(?:\\[a-zA-Z]+|\\\s))*", clean))
    out = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(clean)
        val = clean[m.end():end]
        val = re.sub(r"\\(?:qquad|quad|,|;|!|\s)+", " ", val).strip()
        val = re.sub(r"\s+", " ", val)
        if val:
            out[m.group(1)] = val
    return out


def math_equal_answer(my, expected_values, question=""):
    """Compare a MATH answer against expected values; map A-E letters when choices exist."""
    if my is None:
        return False
    candidates = [my]
    if isinstance(my, str):
        m = re.fullmatch(r"\(?([A-E])\)?", my.strip())
        if m and question:
            choice = _math_choice_map(question).get(m.group(1))
            if choice:
                candidates.append(choice)
    return any(math_equal(c, g) for c in candidates for g in expected_values)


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


def _norm_bbh(value):
    s = str(value if value is not None else "").strip()
    if len(s) >= 3 and s[0] == "(" and s[-1] == ")" and not any(ch.isspace() for ch in s[1:-1]):
        s = s[1:-1]
    return re.sub(r"\s+", " ", s.replace(",", " ")).strip().lower()


def score_math(answers, truth, key="answer", questions=None):
    answers = _answers_by_id(answers, [t["id"] for t in truth])
    questions = questions or {}
    valid = [t for t in truth if not t.get("invalid")]
    correct = answered = 0
    for t in valid:
        tid = str(t["id"])
        my = answers.get(tid)
        if my is not None:
            answered += 1
        q = questions.get(tid, {})
        qtext = q.get("question", "") if isinstance(q, dict) else str(q or "")
        if math_equal_answer(my, accepted_values(t, key), qtext):
            correct += 1
    return correct, len(valid), answered

# ---------- per-benchmark scorers ----------
def score_mc(answers, truth, key="answer", normalize=None):
    answers = _answers_by_id(answers, [t["id"] for t in truth])
    norm = normalize or norm_str
    valid = [t for t in truth if not t.get("invalid")]
    correct = answered = 0
    for t in valid:
        tid = str(t["id"])
        my = answers.get(tid)
        if my is None:
            continue
        answered += 1
        if any(norm(my) == norm(g) for g in accepted_values(t, key)):
            correct += 1
    return correct, len(valid), answered

def score_numeric(answers, truth, key="answer"):
    answers = _answers_by_id(answers, [t["id"] for t in truth])
    valid = [t for t in truth if not t.get("invalid")]
    correct = answered = 0
    for t in valid:
        tid = str(t["id"])
        my = answers.get(tid)
        if my is None:
            continue
        answered += 1
        ok = False
        for g in accepted_values(t, key):
            m, gn = to_number(my), to_number(g)
            if m is not None and gn is not None and abs(m - gn) < 1e-6:
                ok = True; break
            if norm_str(my) == norm_str(g):
                ok = True; break
        if ok:
            correct += 1
    return correct, len(valid), answered

def score_terminal(out_dir, truth):
    """Terminal-agent benchmark. We verify the ACTUAL artifact:
    runs/<RUN_NAME>/<terminal|terminal_hard>/<task>.txt."""
    correct = answered = 0
    for t in truth:
        tid = t["id"]
        task = tid.split("/", 1)[1]
        out_path = os.path.join(out_dir, f"{task}.txt")
        if not os.path.exists(out_path):
            continue
        answered += 1
        with open(out_path) as f:
            my = f.read().strip()
        g = t["answer"]
        m, gv = to_number(my), to_number(g)
        if m is not None and gv is not None and abs(m - gv) < 1e-6:
            correct += 1
        elif norm_str(my) == norm_str(g):
            correct += 1
    return correct, len(truth), answered

def humaneval_answered(solutions_path, truth):
    """HumanEval coverage: questions whose entry_point function is defined."""
    try:
        with open(solutions_path, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return 0
    return sum(1 for t in truth
               if re.search(rf"^def {re.escape(str(t['entry_point']))}\(", text, re.M))

def score_humaneval(solutions_path, truth):
    if not os.path.exists(solutions_path):
        return [(t["id"], False, "no solutions file") for t in truth]
    spec = importlib.util.spec_from_file_location("mysol", solutions_path)
    mod = importlib.util.module_from_spec(spec)
    # typing names used in per-problem prompts may be missing from the combined file
    for _n in ("Any", "List", "Dict", "Tuple", "Set", "Optional", "Union", "Callable",
               "Iterable", "Sequence", "Mapping", "Iterator"):
        mod.__dict__[_n] = getattr(typing, _n)
    try:
        spec.loader.exec_module(mod)
    except Exception as exc:
        return [(t["id"], False, f"solutions import error: {type(exc).__name__}: {exc}")
                for t in truth]
    # module-level functions the model defined (helpers included by prompt, e.g.
    # HumanEval/38's encode_cyclic) — tests may reference them, so keep them in scope
    helpers = {n: o for n, o in vars(mod).items()
               if inspect.isfunction(o)
               and getattr(o, "__code__", None) is not None
               and o.__code__.co_filename == os.path.abspath(solutions_path)}
    results = []
    for t in truth:
        ep = t["entry_point"]
        fn = getattr(mod, ep, None)
        if fn is None:
            results.append((t["id"], False, "function not defined"))
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
            f.write("from typing import Any, List, Dict, Tuple, Set, Optional, Union, Callable, Iterable, Sequence, Mapping, Iterator\n")
            f.write(inspect.getsource(fn))
            f.write("\n\n")
            for n, o in helpers.items():
                if n != ep and re.search(rf"\b{re.escape(n)}\b", t["test"]):
                    f.write(inspect.getsource(o))
                    f.write("\n\n")
            f.write(t["test"])
            f.write(f"\ncheck({ep})\n")
            fname = f.name
        try:
            r = subprocess.run([sys.executable, fname], capture_output=True,
                               text=True, timeout=30)
            ok = (r.returncode == 0)
            err = (r.stderr.strip() or r.stdout.strip())[:200]
        except subprocess.TimeoutExpired:
            ok, err = False, "timeout"
        finally:
            os.unlink(fname)
        results.append((t["id"], ok, err))
    return results

def load_time(run_dir, test):
    """Read time from runs/<RUN_NAME>/time_<test>.txt, return seconds or None."""
    fp = os.path.join(run_dir, f"time_{test}.txt")
    if not os.path.exists(fp):
        return None
    with open(fp) as f:
        content = f.read().strip()
    # Try to parse a number from the file
    m = re.search(r"(\d+\.?\d*)", content)
    if m:
        return float(m.group(1))
    return None

BENCH_NAMES = ["mmlu", "gsm8k", "hellaswag", "arc", "math", "winogrande", "bbh", "mmlu_pro", "supergpqa", "gpqa", "aime", "humaneval", "terminal", "terminal_hard", "classeval", "polyglot"]

def resolve_run(argv):
    """argv[1] is a RUN_NAME or a bare MODEL; argv[2] (optional) a RUN_ID.
    Returns (run_name, run_dir)."""
    name = argv[1]
    run_dir = os.path.join(OUT, "runs", name)
    if os.path.isdir(run_dir):
        return name, run_dir
    if len(argv) >= 3:  # explicit <MODEL> <RUN_ID>
        cand = f"{name}_{argv[2]}"
        if os.path.isdir(os.path.join(OUT, "runs", cand)):
            return cand, os.path.join(OUT, "runs", cand)
        print(f"!! no runs/{cand}/ directory (given: {name} {argv[2]})")
        sys.exit(1)
    # bare model name -> newest runs/<name>_* directory
    cands = [d for d in glob.glob(os.path.join(OUT, "runs", name + "_*"))
             if os.path.isdir(d)]
    if not cands:
        return name, run_dir  # let the caller print the usual 'missing' error
    def newest(d):
        fp = os.path.join(d, "answers.json")
        return os.path.getmtime(fp) if os.path.exists(fp) else os.path.getmtime(d)
    cands.sort(key=newest, reverse=True)
    picked = os.path.basename(cands[0])
    if len(cands) > 1:
        others = ", ".join(os.path.basename(c) for c in cands[1:])
        print(f"=== '{name}' matched {len(cands)} runs; scoring the newest: {picked}"
              f" (others: {others} — pass <MODEL> <RUN_ID> to pick one) ===")
    else:
        print(f"=== resolved '{name}' -> run {picked} ===")
    return picked, cands[0]

def main():
    if len(sys.argv) < 2:
        print("usage: score.py <model_name> [run_id]")
        sys.exit(1)
    model, run_dir = resolve_run(sys.argv)
    ans_path = os.path.join(run_dir, "answers.json")
    sol_path = os.path.join(run_dir, "solutions.py")
    if not os.path.exists(ans_path):
        print(f"missing {ans_path} (run it first: ./run.sh <MODEL> [RUN_ID])")
        sys.exit(1)
    with open(ans_path) as f:
        A = json.load(f)

    print("=" * 64)
    print(f"RESULTS — model: {model}")
    print("=" * 64)
    summary = {}
    loop_benches = []

    def report(name, correct, total, kind, test_name=None, answered=None):
        answered = total if answered is None else max(0, min(answered, total))
        complete = answered == total
        acc = 100 * correct / answered if answered else 0
        t = load_time(run_dir, test_name) if test_name else None
        t_str = f"  [{t:.1f}s]" if t is not None else ""
        note = "" if complete else f"  incomplete: {answered}/{total} answered"
        print(f"{name:12s} {correct:4d}/{answered:<4d} = {acc:6.1f}%   ({kind}){note}{t_str}")
        entry = {"correct": correct, "total": total, "answered": answered,
                 "acc": round(acc, 2), "complete": complete}
        if not complete:
            entry["unanswered"] = total - answered
        if test_name:
            touts = load_timeouts(run_dir, test_name)
            if touts:
                entry["timeouts"] = touts
                print(f"  timeout: {', '.join(str(x.get('id', '')) for x in touts)}")
        if t is not None:
            entry["time_s"] = t
        summary[name] = entry

    # detect loop markers written by _progress.py
    for b in BENCH_NAMES:
        marker = os.path.join(run_dir, f".loop_{b}")
        if os.path.exists(marker):
            with open(marker) as f:
                loop_benches.append((b, f.read().strip()))

    # MMLU
    c, n, a = score_mc(A.get("mmlu", {}), load("truth_mmlu.json"))
    report("MMLU", c, n, "MC", "mmlu", answered=a)
    # GSM8K
    c, n, a = score_numeric(A.get("gsm8k", {}), load("truth_gsm8k.json"))
    report("GSM8K", c, n, "math", "gsm8k", answered=a)
    # HellaSwag
    c, n, a = score_mc(A.get("hellaswag", {}), load("truth_hellaswag.json"))
    report("HellaSwag", c, n, "MC", "hellaswag", answered=a)
    # ARC
    c, n, a = score_mc(A.get("arc", {}), load("truth_arc.json"))
    report("ARC-Chall", c, n, "MC", "arc", answered=a)
    # MATH (LaTeX-aware equivalence; plain numeric fallback kept for other benches)
    qpath = os.path.join(OUT, "questions", "questions_math.json")
    math_q = {}
    if os.path.exists(qpath):
        with open(qpath) as qf:
            math_q = {str(q["id"]): q for q in json.load(qf)}
    c, n, a = score_math(A.get("math", {}), load("truth_math.json"), questions=math_q)
    report("MATH", c, n, "math", "math", answered=a)
    # WinoGrande
    c, n, a = score_mc(A.get("winogrande", {}), load("truth_winogrande.json"))
    report("WinoGrande", c, n, "MC", "winogrande", answered=a)
    # BBH
    c, n, a = score_mc(A.get("bbh", {}), load("truth_bbh.json"), normalize=_norm_bbh)
    report("BBH", c, n, "exact", "bbh", answered=a)
    # MMLU-Pro
    c, n, a = score_mc(A.get("mmlu_pro", {}), load("truth_mmlu_pro.json"))
    report("MMLU-Pro", c, n, "MC", "mmlu_pro", answered=a)
    # SuperGPQA
    c, n, a = score_mc(A.get("supergpqa", {}), load("truth_supergpqa.json"))
    report("SuperGPQA", c, n, "MC", "supergpqa", answered=a)
    # GPQA
    c, n, a = score_mc(A.get("gpqa", {}), load("truth_gpqa.json"))
    report("GPQA", c, n, "MC", "gpqa", answered=a)
    # AIME
    c, n, a = score_numeric(A.get("aime", {}), load("truth_aime.json"))
    report("AIME", c, n, "math", "aime", answered=a)
    # HumanEval
    he_truth = load("truth_humaneval.json")
    res = score_humaneval(sol_path, he_truth)
    passed = sum(1 for _, ok, _ in res if ok)
    n = len(res)
    report("HumanEval", passed, n, "code", "humaneval",
           answered=humaneval_answered(sol_path, he_truth))
    fails = [tid for tid, ok, _ in res if not ok]
    if fails:
        print(f"  HumanEval fails: {fails}")
    # Terminal (agent)
    if os.path.exists(os.path.join(OUT, "truth", "truth_terminal.json")):
        c, n, a = score_terminal(os.path.join(run_dir, "terminal"), load("truth_terminal.json"))
        report("Terminal", c, n, "agent", "terminal", answered=a)
    # Terminal-hard (agent)
    if os.path.exists(os.path.join(OUT, "truth", "truth_terminal_hard.json")):
        c, n, a = score_terminal(os.path.join(run_dir, "terminal_hard"), load("truth_terminal_hard.json"))
        report("TermHard", c, n, "agent", "terminal_hard", answered=a)
    # ClassEval / Aider Polyglot code tasks (hidden tests executed host-side)
    for key, label in (("classeval", "ClassEval"), ("polyglot", "Polyglot")):
        tpath = os.path.join(OUT, "truth", f"truth_{key}.json")
        if os.path.exists(tpath):
            truth = load(f"truth_{key}.json")
            c, n, a, fails = codebench.score_code_bench(key, run_dir, truth, workers=6)
            report(label, c, n, "code", key, answered=a)
            if fails:
                shown = ", ".join(tid for tid, _ in fails[:20])
                more = f" (+{len(fails) - 20} more)" if len(fails) > 20 else ""
                print(f"  {label} fails: {shown}{more}")

    report_names = {"mmlu": "MMLU", "gsm8k": "GSM8K", "hellaswag": "HellaSwag",
                    "arc": "ARC-Chall", "math": "MATH", "winogrande": "WinoGrande",
                    "bbh": "BBH", "mmlu_pro": "MMLU-Pro", "supergpqa": "SuperGPQA",
                    "gpqa": "GPQA", "aime": "AIME", "humaneval": "HumanEval",
                    "terminal": "Terminal", "terminal_hard": "TermHard",
                    "classeval": "ClassEval", "polyglot": "Polyglot"}
    loop_benches = [(b, r) for b, r in loop_benches
                    if not (summary.get(report_names.get(b, b)) or {}).get("complete")]

    # overall: scored over answered questions; incomplete coverage is flagged
    tot_c = sum(v["correct"] for v in summary.values())
    tot_n = sum(v["total"] for v in summary.values())
    tot_a = sum(v["answered"] for v in summary.values())
    complete = tot_a == tot_n
    tot_time = sum(v.get("time_s", 0) for v in summary.values())
    print("-" * 64)
    time_str = f"  [{tot_time:.1f}s]" if any(v.get("time_s") for v in summary.values()) else ""
    cov = "" if complete else f"  incomplete: {tot_a}/{tot_n} answered"
    print(f"OVERALL      {tot_c}/{tot_a} = {100*tot_c/tot_a if tot_a else 0:.1f}%{cov}{time_str}")

    # loop footnotes
    if loop_benches:
        print()
        print("!!! LOOP DETECTION FOOTNOTES !!!")
        for bench_key, reason in loop_benches:
            print(f"  * {bench_key}: loop abort — {reason}")

    timeout_notes = []
    for bench_label, entry in summary.items():
        for item in entry.get("timeouts", []):
            timeout_notes.append({"bench": bench_label, **item})
    if timeout_notes:
        print()
        print("!!! QUESTION TIMEOUTS !!!")
        for item in timeout_notes:
            print(f"  * {item.get('bench')}: {item.get('id')} — {item.get('reason', 'timeout')}")

    overall = {"correct": tot_c, "total": tot_n, "answered": tot_a,
               "acc": round(100 * tot_c / tot_a, 2) if tot_a else 0.0,
               "complete": complete}
    if not complete:
        overall["unanswered"] = tot_n - tot_a
    if any(v.get("time_s") for v in summary.values()):
        overall["time_s"] = round(tot_time, 1)
    if loop_benches:
        overall["loop_benches"] = [{"bench": b, "reason": r} for b, r in loop_benches]
    if timeout_notes:
        overall["timeouts"] = len(timeout_notes)

    results_dir = os.path.join(OUT, "results")
    os.makedirs(results_dir, exist_ok=True)
    with open(os.path.join(results_dir, f"results_{model}.json"), "w") as f:
        json.dump({"model": model, "per_benchmark": summary,
                   "overall": overall},
                  f, ensure_ascii=False, indent=2)
    print(f"[saved] results/results_{model}.json")

if __name__ == "__main__":
    main()
