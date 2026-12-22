"""Prepare the four harder replacement benchmarks and trim the four 200-item text benches."""
import ast
import json
import os
import random
import re
from datasets import load_dataset

OUT = os.path.dirname(os.path.abspath(__file__))
SEED = 20261222
OLD_RUNS = [
    "avalon-qwen3.8-flash-next_20261221-202931",
    "mistral5-nano-95b-a7b-compact_20261222-115820",
]


def _load(path):
    with open(os.path.join(OUT, path), encoding="utf-8") as f:
        return json.load(f)


def _save(path, data):
    with open(os.path.join(OUT, path), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _opts(value):
    if isinstance(value, str):
        try:
            return ast.literal_eval(value)
        except Exception:
            try:
                return json.loads(value)
            except Exception:
                return [x.strip() for x in value.split(",")]
    return list(value or [])


def _answer_map(bench):
    out = []
    for run in OLD_RUNS:
        p = os.path.join(OUT, "runs", run, "answers.json")
        if not os.path.exists(p):
            continue
        ans = (json.load(open(p, encoding="utf-8")).get(bench) or {})
        norm = {str(k): v for k, v in ans.items()}
        for k, v in ans.items():
            ks = str(k)
            if "_" in ks:
                norm.setdefault(ks.rsplit("_", 1)[-1], v)
        out.append(norm)
    return out


def _same_answer(a, b):
    return str(a).strip().lower() == str(b).strip().lower()


def trim_bench(bench, target=100):
    qs = _load(f"questions/questions_{bench}.json")
    tr = _load(f"truth/truth_{bench}.json")
    tmap = {str(t["id"]): t for t in tr}
    maps = _answer_map(bench)
    remove = []
    for q in qs:
        tid = str(q["id"])
        t = tmap.get(tid, {})
        if t.get("invalid"):
            remove.append(tid)
            continue
        if len(remove) >= len(qs) - target:
            continue
        vals = [m.get(tid) for m in maps]
        if len(vals) == len(OLD_RUNS) and all(v is not None for v in vals):
            exp = t.get("answer")
            if all(_same_answer(v, exp) for v in vals) and all(_same_answer(vals[0], v) for v in vals):
                remove.append(tid)
    if len(remove) < len(qs) - target:
        # fall back to questions both models answered correctly
        for q in qs:
            tid = str(q["id"])
            if tid in remove or tmap.get(tid, {}).get("invalid"):
                continue
            if len(remove) >= len(qs) - target:
                break
            vals = [m.get(tid) for m in maps]
            exp = tmap.get(tid, {}).get("answer")
            if len(vals) == len(OLD_RUNS) and all(v is not None and _same_answer(v, exp) for v in vals):
                remove.append(tid)
    remove = set(remove[:len(qs) - target])
    # For equally easy both-correct items, drop shorter prompts first.
    def plen(q):
        for k in ("question", "ctx", "sentence", "input"):
            if q.get(k):
                extra = sum(len(str(x)) for x in (q.get("choices") or q.get("endings") or q.get("options") or []))
                return len(str(q[k])) + extra
        return 0
    candidates = [q for q in qs if str(q["id"]) in remove and not tmap.get(str(q["id"]), {}).get("invalid")]
    if len(candidates) > len(remove):
        candidates.sort(key=plen)
        drop = {str(q["id"]) for q in candidates[:len(remove)]}
        drop |= {str(q["id"]) for q in qs if tmap.get(str(q["id"]), {}).get("invalid")}
        remove = drop
    qs2 = [q for q in qs if str(q["id"]) not in remove]
    tr2 = [t for t in tr if str(t["id"]) not in remove]
    assert len(qs2) == target, (bench, len(qs2))
    _save(f"questions/questions_{bench}.json", qs2)
    _save(f"truth/truth_{bench}.json", tr2)
    print(f"trimmed {bench}: {len(qs)} -> {len(qs2)}")


def do_mmlu_pro():
    rng = random.Random(SEED)
    ds = load_dataset("TIGER-Lab/MMLU-Pro", split="test")
    idx = list(range(len(ds)))
    rng.shuffle(idx)
    qs, tr = [], []
    for i in idx:
        r = ds[i]
        opts = _opts(r["options"])
        if len(opts) < 4:
            continue
        tid = str(r["question_id"])
        qs.append({"id": tid, "question": r["question"], "choices": opts, "category": r.get("category", "")})
        tr.append({"id": tid, "answer": str(r["answer"]).strip().upper()})
        if len(qs) >= 100:
            break
    _save("questions/questions_mmlu_pro.json", qs)
    _save("truth/truth_mmlu_pro.json", tr)
    print("mmlu_pro", len(qs))


def do_supergpqa():
    rng = random.Random(SEED + 1)
    ds = load_dataset("m-a-p/SuperGPQA", split="train")
    idx = [i for i in range(len(ds)) if str(ds[i].get("difficulty", "")).lower() == "hard"]
    rng.shuffle(idx)
    qs, tr = [], []
    for i in idx:
        r = ds[i]
        opts = _opts(r["options"])
        ans = str(r.get("answer_letter") or "").strip().upper()
        if len(opts) < 4 or not ans:
            continue
        tid = str(r.get("uuid") or i)
        qs.append({"id": tid, "question": r["question"], "choices": opts,
                   "discipline": r.get("discipline", ""), "field": r.get("field", "")})
        tr.append({"id": tid, "answer": ans})
        if len(qs) >= 100:
            break
    _save("questions/questions_supergpqa.json", qs)
    _save("truth/truth_supergpqa.json", tr)
    print("supergpqa", len(qs))


def do_gpqa():
    rng = random.Random(SEED + 2)
    ds = load_dataset("hendrydong/gpqa_diamond_mc", split="test")
    idx = list(range(len(ds)))
    rng.shuffle(idx)
    qs, tr = [], []
    for i in idx:
        r = ds[i]
        sol = str(r.get("solution") or "")
        m = re.search(r"\\boxed\{\s*([A-Da-d])\s*\}", sol)
        if not m:
            continue
        prob = str(r["problem"])
        prob = re.sub(r"\n\s*Please write your final answer.*$", "", prob, flags=re.S).strip()
        tid = f"gpqa_{i}"
        qs.append({"id": tid, "question": prob, "domain": r.get("domain", "")})
        tr.append({"id": tid, "answer": m.group(1).upper()})
        if len(qs) >= 100:
            break
    _save("questions/questions_gpqa.json", qs)
    _save("truth/truth_gpqa.json", tr)
    print("gpqa", len(qs))


def do_aime():
    rng = random.Random(SEED + 3)
    qs, tr = [], []
    sources = [
        ("MathArena/aime_2026", "train", "problem", "answer", 30),
        ("MathArena/aime_2025", "train", "problem", "answer", 30),
        ("Maxwell-Jia/AIME_2024", "train", "Problem", "Answer", 30),
    ]
    for path, split, qcol, acol, take in sources:
        ds = load_dataset(path, split=split)
        for i, r in enumerate(ds):
            if i >= take:
                break
            year = re.search(r"(\d{4})", path).group(1)
            tid = f"aime_{year}_{i}"
            qs.append({"id": tid, "question": str(r[qcol]), "year": year})
            tr.append({"id": tid, "answer": str(r[acol]).strip()})
    ds = load_dataset("AXCXEPT/AIME_1983_2023", split="train")
    old = [r for r in ds if str(r.get("Year")) == "2023"]
    rng.shuffle(old)
    for i, r in enumerate(old[:10]):
        tid = f"aime_2023_{r.get('ID', i)}"
        qs.append({"id": tid, "question": str(r["Question"]), "year": "2023"})
        tr.append({"id": tid, "answer": str(r["Answer"]).strip()})
    assert len(qs) == 100, len(qs)
    _save("questions/questions_aime.json", qs)
    _save("truth/truth_aime.json", tr)
    print("aime", len(qs))


if __name__ == "__main__":
    for b in ("mmlu", "hellaswag", "arc", "winogrande"):
        trim_bench(b, 100)
    do_mmlu_pro()
    do_supergpqa()
    do_gpqa()
    do_aime()
