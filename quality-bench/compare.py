"""Aggregate all bench/results/results_*.json into one comparison table.

Fixed total width = 235 chars. The config column shows the llama-swap config model name matched
against the run name (longest prefix); runs without a match fall back to the GGUF filename from
the run meta / model_files.json. Long names and notes are truncated with an ellipsis.
Meta columns: Ctx = context window in use (k/M shorthand), Cmp = auto-detected context compactions,
Seed = generation seed pinning sampling ("-" = random).
"""
import json, os, glob, re

OUT = os.path.dirname(os.path.abspath(__file__))
SWAP_CONFIG = os.environ.get("BENCH_SWAP_CONFIG",
                             os.path.expanduser("~/llama-swap/config.yml"))
BENCHES = ["MMLU", "GSM8K", "HellaSwag", "ARC-Chall", "MATH",
           "WinoGrande", "BBH", "MMLU-Pro", "SuperGPQA", "GPQA", "AIME",
           "HumanEval", "Terminal", "TermHard", "ClassEval", "Polyglot"]

FIXED_WIDTH = 263
FILE_W = 48
BENCH_W = 7
OVERALL_W = 8
TIME_W = 12
CTX_W = 7
CMP_W = 4
SEED_W = 9
NOTE_W = 62
# FILE_W + BENCH_W*len(BENCHES) + OVERALL_W + TIME_W + CTX_W + CMP_W + SEED_W + NOTE_W + 1 (sep) == 235

# alias -> GGUF filename; fallback for runs whose meta lacks an auto-resolved model_file
MODEL_FILES = {}
_mp = os.path.join(OUT, "model_files.json")
if os.path.exists(_mp):
    with open(_mp) as _f:
        MODEL_FILES = json.load(_f)


def resolve_model(run_name):
    """Match run_name against known model aliases (longest first)."""
    for model in sorted(MODEL_FILES, key=len, reverse=True):
        if run_name == model or run_name.startswith(model + "_"):
            return model
    # fallback: partition on first underscore
    return run_name.partition("_")[0]


def load_swap_models():
    """Model keys from the llama-swap config (lines '  <key>:' under 'models:')."""
    keys = []
    try:
        with open(SWAP_CONFIG) as f:
            in_models = False
            for line in f:
                if line.rstrip() == "models:":
                    in_models = True
                    continue
                if in_models:
                    if line and not line[0].isspace():
                        break  # next top-level section
                    m = re.match(r"^  (\S[^:]*):\s*$", line)
                    if m:
                        keys.append(m.group(1))
    except OSError:
        pass
    return keys


SWAP_MODELS = load_swap_models()


def resolve_swap_name(run_name):
    """llama-swap config name for a run (longest matching prefix), else None."""
    for model in sorted(SWAP_MODELS, key=len, reverse=True):
        if run_name == model or run_name.startswith(model + "_"):
            return model
    return None

# short column labels (fit in BENCH_W)
SHORT = {
    "MMLU": "MMLU", "GSM8K": "GSM8K", "HellaSwag": "Hella",
    "ARC-Chall": "ARC", "MATH": "MATH", "WinoGrande": "Wino",
    "BBH": "BBH", "MMLU-Pro": "MMLU-P", "SuperGPQA": "SGPQA", "GPQA": "GPQA",
    "AIME": "AIME", "HumanEval": "HumEv", "Terminal": "Term",
    "TermHard": "TermH", "ClassEval": "Class", "Polyglot": "Poly",
}


def trunc(s, w):
    if len(s) <= w:
        return s
    return s[:w - 1] + "…"


def load_timing(model, d):
    return d.get("overall", {}).get("time_s")


def fmt_time(t):
    """Time is always seconds — no rounding to minutes/hours."""
    if t is None:
        return "-"
    return f"{t:.1f}s"


MULT = {"": 1, "k": 10**3, "m": 10**6, "g": 10**9, "t": 10**12}


def ctx_tokens(v):
    """Context size as int tokens; accepts 128k / 1.0M shorthand, None if unparseable."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return int(v)
    s = str(v).strip().lower().replace(",", "").replace("_", "").replace(" ", "")
    m = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?)([kmgt]?)[i]?b?", s)
    if not m:
        return None
    return int(float(m.group(1)) * MULT[m.group(2)])


def fmt_ctx(v):
    """Ctx cell; unparseable values are shown verbatim rather than crashing the table."""
    if v is None or (isinstance(v, str) and not v.strip()):
        return "-"
    n = ctx_tokens(v)
    if n is None:
        return str(v)
    if n <= 0:
        return "-"
    if n >= 10**6:
        return f"{n / 10**6:.1f}M"
    return f"{n // 1000}k" if n >= 1000 else str(n)


def load_meta(model):
    fp = os.path.join(OUT, "meta", f"meta_{model}.json")
    if os.path.exists(fp):
        with open(fp) as f:
            return json.load(f)
    return None


def main():
    files = sorted(glob.glob(os.path.join(OUT, "results", "results_*.json")))
    if not files:
        print("no results/results_*.json found")
        return
    rows = {}
    for fp in files:
        with open(fp) as f:
            d = json.load(f)
        rows[d["model"]] = d

    title = "COMPARISON (same fixed sample, seed=1234)"
    print("=" * FIXED_WIDTH)
    print(title)
    print("=" * FIXED_WIDTH)

    hdr = f"{'config':<{FILE_W}s}"
    for b in BENCHES:
        hdr += f"{SHORT[b]:>{BENCH_W}s}"
    hdr += f"{'OVERALL':>{OVERALL_W}s}"
    hdr += f"{'Time':>{TIME_W}s}"
    hdr += f"{'Ctx':>{CTX_W}s}"
    hdr += f"{'Cmp':>{CMP_W}s}"
    hdr += f"{'Seed':>{SEED_W}s}"
    hdr += f" {'Note':<{NOTE_W}s}"
    print(hdr)
    print("-" * FIXED_WIDTH)

    for run_name, d in rows.items():
        model = resolve_model(run_name)
        meta = load_meta(run_name) or {}
        fname = (resolve_swap_name(run_name)
                 or meta.get("model_file")
                 or MODEL_FILES.get(model, model))
        row = f"{trunc(fname, FILE_W):<{FILE_W}s}"
        for b in BENCHES:
            v = d["per_benchmark"].get(b)
            row += f"{v['acc']:>{BENCH_W - 1}.1f}%" if v else f"{'-':>{BENCH_W}s}"
        row += f"{d['overall']['acc']:>{OVERALL_W - 1}.1f}%"
        row += f"{fmt_time(load_timing(run_name, d)):>{TIME_W}s}"
        row += f"{fmt_ctx(meta.get('context_size')):>{CTX_W}s}"
        cmp_ = meta.get("compactions")
        row += f"{(str(cmp_) if cmp_ is not None else '-'):>{CMP_W}s}"
        seed = meta.get("seed")
        row += f"{(str(seed) if seed is not None else '-'):>{SEED_W}s}"
        note = meta.get("notes")
        row += f" {trunc(note, NOTE_W):<{NOTE_W}s}" if note else f" {'-':<{NOTE_W}s}"
        print(row)

    print("=" * FIXED_WIDTH)

    # loop footnotes
    any_loops = False
    for run_name, d in rows.items():
        loops = d.get("overall", {}).get("loop_benches")
        if loops:
            if not any_loops:
                any_loops = True
                print()
                print("!!! LOOP DETECTION FOOTNOTES !!!")
            run_label = resolve_model(run_name)
            for entry in loops:
                bench = entry["bench"]
                reason = entry["reason"]
                print(f"  * {run_label} / {bench}: loop abort — {reason}")


if __name__ == "__main__":
    main()
