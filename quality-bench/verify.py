#!/usr/bin/env python3
"""Host-side quick verification of a run against truth."""
import importlib.util
import json
import os
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("qb_score", os.path.join(DIR, "score.py"))
score = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(score)

def load_truth(bench):
    path = os.path.join(DIR, "truth", f"truth_{bench}.json")
    with open(path) as f:
        return json.load(f)

def score_bench(bench, answers, truth):
    by_id = {str(item["id"]): item for item in truth}
    questions = {}
    qpath = os.path.join(DIR, "questions", f"questions_{bench}.json")
    if os.path.exists(qpath):
        with open(qpath) as f:
            questions = {str(q["id"]): q for q in json.load(f)}
    missing = [qid for qid, item in by_id.items()
               if not item.get("invalid") and qid not in answers]
    if bench == "math":
        correct, total, answered = score.score_math(answers, truth, questions=questions)
    elif bench in ("gsm8k", "aime"):
        correct, total, answered = score.score_numeric(answers, truth)
    elif bench == "bbh":
        correct, total, answered = score.score_mc(answers, truth, normalize=score._norm_bbh)
    else:
        correct, total, answered = score.score_mc(answers, truth)
    return correct, total, answered, missing

def main():
    model = sys.argv[1] if len(sys.argv) > 1 else None
    if not model:
        print("Usage: python3 verify.py <RUN_NAME>   (e.g. qwen3.8-27b-IQ3S_20250926-120000)")
        sys.exit(1)

    run_dir = os.path.join(DIR, "runs", model)
    if not os.path.isdir(run_dir):
        print(f"ERROR: {run_dir} does not exist. Run the benchmark first.")
        sys.exit(1)

    # Text benchmarks (answers in answers.json)
    ans_path = os.path.join(run_dir, "answers.json")
    text_benches = ["mmlu", "gsm8k", "arc", "hellaswag", "math", "winogrande", "bbh", "mmlu_pro", "supergpqa", "gpqa", "aime"]

    total_correct = 0
    total_questions = 0

    if os.path.isfile(ans_path):
        with open(ans_path) as f:
            all_answers = json.load(f)
        for bench in text_benches:
            if bench not in all_answers:
                print(f"  {bench}: MISSING (no answers)")
                continue
            truth = load_truth(bench)
            correct, total, answered, missing = score_bench(bench, all_answers[bench], truth)
            total_correct += correct
            total_questions += answered
            status = "OK" if not missing else f"incomplete {answered}/{total}"
            touts = score.load_timeouts(run_dir, bench)
            if touts:
                status += " timeout: " + ",".join(str(t.get("id", "")) for t in touts)
            pct = 100 * correct / answered if answered else 0
            print(f"  {bench:12s}: {correct}/{answered} ({pct:.1f}%) [{status}]")

    # Terminal benchmarks (per-run out files: runs/<RUN_NAME>/<bench>/<task>.txt)
    for bench, sub in [("terminal", "terminal"), ("terminal_hard", "terminal_hard")]:
        truth = load_truth(bench)
        correct, total, answered = score.score_terminal(os.path.join(run_dir, sub), truth)
        total_correct += correct
        total_questions += answered
        pct = 100 * correct / answered if answered else 0
        status = "" if answered == total else f" [incomplete {answered}/{total}]"
        touts = score.load_timeouts(run_dir, bench)
        if touts:
            status += " [timeout: " + ",".join(str(t.get("id", "")) for t in touts) + "]"
        print(f"  {bench:12s}: {correct}/{answered} ({pct:.1f}%){status}")

    # HumanEval (code solutions)
    he_path = os.path.join(run_dir, "solutions.py")
    if os.path.isfile(he_path):
        print(f"  {'humaneval':12s}: (requires pytest execution, see score.py)")
    # ClassEval / Polyglot task dirs (hidden tests execute in score.py)
    for bench in ("classeval", "polyglot"):
        tpath = os.path.join(DIR, "truth", f"truth_{bench}.json")
        if not os.path.isfile(tpath):
            continue
        truth = json.load(open(tpath))
        done = sum(1 for item in truth if os.path.exists(
            os.path.join(run_dir, bench, "tasks", str(item["id"]), ".done")))
        print(f"  {bench:12s}: {done}/{len(truth)} done (hidden tests: run score.py)")

    pct = 100 * total_correct / total_questions if total_questions else 0
    print(f"\n  OVERALL: {total_correct}/{total_questions} ({pct:.1f}%)")

if __name__ == "__main__":
    main()
