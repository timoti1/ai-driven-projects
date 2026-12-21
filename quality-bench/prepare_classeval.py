"""Prepare ClassEval 100-task class-level Python benchmark (filtered runnable sample).

Source: FudanSELab/ClassEval data/ClassEval_data.json (100 class-level tasks).
Excluded tasks whose tests require unavailable third-party packages or are broken on
the current Python/numpy (or are nondeterministic): 17,28,31,34,35,38,44,45,48,51,52,58,69,93.
Writes questions_classeval.json, truth_classeval.json and code_tasks/classeval/<id>/.
"""
import json, os, sys

OUT = os.path.dirname(os.path.abspath(__file__))
SKIP = {17, 28, 31, 34, 35, 38, 44, 45, 48, 51, 52, 58, 69, 93}
SOURCE = os.environ.get("CLASSEVAL_SOURCE", "/mnt/d/lmstudio/tmp-qb-sources/ClassEval_data.json")


def main():
    data = json.load(open(SOURCE, encoding="utf-8"))
    qs, tr = [], []
    tasks_root = os.path.join(OUT, "code_tasks", "classeval")
    for item in data:
        num = int(item["task_id"].split("_")[1])
        if num in SKIP:
            continue
        tid = item["task_id"]
        task_dir = os.path.join(tasks_root, tid)
        os.makedirs(task_dir, exist_ok=True)
        with open(os.path.join(task_dir, "solution.py"), "w", encoding="utf-8") as f:
            f.write(item["skeleton"].rstrip() + "\n")
        with open(os.path.join(task_dir, "task.md"), "w", encoding="utf-8") as f:
            f.write(f"# {tid} — {item['class_name']}\n\n"
                    + (item.get("class_description") or "").strip() + "\n\n"
                    "Complete the class in `solution.py` (method signatures and contract "
                    "docstrings are in the skeleton). Hidden unit tests run after submission.\n")
        prompt = (item.get("class_description") or item["skeleton"]).strip()
        qs.append({"id": tid, "task_id": tid, "class_name": item["class_name"],
                   "task_dir": f"classeval/tasks/{tid}", "files": ["solution.py"],
                   "prompt": prompt[:1200]})
        tr.append({"id": tid, "class_name": item["class_name"],
                   "test": item["test"], "test_classes": item.get("test_classes", []),
                   "import_statement": item.get("import_statement", []),
                   "solution_code": item["solution_code"]})
    os.makedirs(os.path.join(OUT, "questions"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "truth"), exist_ok=True)
    json.dump(qs, open(os.path.join(OUT, "questions", "questions_classeval.json"), "w"),
              ensure_ascii=False, indent=2)
    json.dump(tr, open(os.path.join(OUT, "truth", "truth_classeval.json"), "w"),
              ensure_ascii=False, indent=2)
    print(f"[ok] classeval: {len(qs)} tasks")


if __name__ == "__main__":
    main()
