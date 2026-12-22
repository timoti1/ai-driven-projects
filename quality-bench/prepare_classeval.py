"""Prepare ClassEval 100-task class-level Python benchmark (filtered runnable sample).

Source: FudanSELab/ClassEval data/ClassEval_data.json (100 class-level tasks).
Excluded tasks whose tests require unavailable third-party packages or are broken on
the current Python/numpy (or are nondeterministic): 17,28,31,34,35,38,44,45,48,51,52,58,69,93.
Writes questions_classeval.json, truth_classeval.json and code_tasks/classeval/<id>/.
"""
import ast, json, os, sys

OUT = os.path.dirname(os.path.abspath(__file__))
SKIP = {1, 3, 6, 17, 34, 38, 44, 45, 48, 51, 52, 58, 69, 93}
HARDENED = {
    "ClassEval_7", "ClassEval_8", "ClassEval_9", "ClassEval_10", "ClassEval_11",
    "ClassEval_21", "ClassEval_22", "ClassEval_24", "ClassEval_26", "ClassEval_29",
    "ClassEval_37", "ClassEval_41", "ClassEval_42", "ClassEval_47", "ClassEval_60",
    "ClassEval_63", "ClassEval_64", "ClassEval_70", "ClassEval_71", "ClassEval_72",
    "ClassEval_76", "ClassEval_79", "ClassEval_80", "ClassEval_83", "ClassEval_86",
    "ClassEval_87", "ClassEval_95", "ClassEval_99",
}
SOURCE = os.environ.get("CLASSEVAL_SOURCE", "/mnt/d/lmstudio/tmp-qb-sources/ClassEval_data.json")


def strip_docstrings(src):
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.body and isinstance(node.body[0], ast.Expr) \
                    and isinstance(node.body[0].value, ast.Constant) \
                    and isinstance(node.body[0].value.value, str):
                if len(node.body) == 1:
                    node.body[0] = ast.Pass()
                else:
                    node.body.pop(0)
    ast.fix_missing_locations(tree)
    return ast.unparse(tree) + "\n"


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
        hardened = tid in HARDENED
        skel = item["skeleton"]
        if hardened:
            if tid == "ClassEval_22":
                skel = skel.replace(
                    '        ["CS101", "CS102"]\n\n    def get_students_by_major',
                    '        ["CS101", "CS102"]\n        """\n\n    def get_students_by_major')
            skel = strip_docstrings(skel)
        with open(os.path.join(task_dir, "solution.py"), "w", encoding="utf-8") as f:
            f.write(skel.rstrip() + "\n")
        name = item["class_name"]
        if hardened:
            desc = (f"Complete the class `{name}` in `solution.py` using only the method "
                    "signatures and names. Hidden unit tests run after submission.\n")
            prompt = f"{name}: complete the class in solution.py from its method signatures (no hints)."
        else:
            desc = (item.get("class_description") or "").strip()
            prompt = (item.get("class_description") or item["skeleton"]).strip()
        with open(os.path.join(task_dir, "task.md"), "w", encoding="utf-8") as f:
            f.write(f"# {tid} — {name}\n\n{desc}\n\n")
        test = item["test"]
        sol = item["solution_code"]
        if tid == "ClassEval_31":
            test = test.replace(
                "self.assertEqual(DataStatistics4.correlation_coefficient([1, 2, 3], [1, 2, 4]), 0.9819805060619659)",
                "self.assertAlmostEqual(DataStatistics4.correlation_coefficient([1, 2, 3], [1, 2, 4]), 0.9819805060619659, places=12)")
        qs.append({"id": tid, "task_id": tid, "class_name": name,
                   "task_dir": f"classeval/tasks/{tid}", "files": ["solution.py"],
                   "prompt": prompt[:1200]})
        tr.append({"id": tid, "class_name": name, "test": test,
                   "test_classes": item.get("test_classes", []),
                   "import_statement": item.get("import_statement", []),
                   "solution_code": sol})
    os.makedirs(os.path.join(OUT, "questions"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "truth"), exist_ok=True)
    json.dump(qs, open(os.path.join(OUT, "questions", "questions_classeval.json"), "w"),
              ensure_ascii=False, indent=2)
    json.dump(tr, open(os.path.join(OUT, "truth", "truth_classeval.json"), "w"),
              ensure_ascii=False, indent=2)
    print(f"[ok] classeval: {len(qs)} tasks")


if __name__ == "__main__":
    main()
