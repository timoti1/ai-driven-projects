"""Prepare Aider Polyglot benchmark sample runnable with the local toolchain.

Source: Aider-AI/polyglot-benchmark (Exercism exercises).
Included: Python (34), JavaScript (46; grep, parallel-letter-frequency, word-search
excluded because they need Jest/Babel CommonJS transforms), C++ (24; gigasecond and
meetup excluded because they need Boost). Total 104 tasks; hidden tests live in
truth/code_tests/polyglot and are not mounted into the model container.
"""
import json, os, shutil, sys

OUT = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("POLYGLOT_SOURCE", "/mnt/d/lmstudio/tmp-qb-sources/polyglot-benchmark")
SKIP = {
    "javascript": {"grep", "parallel-letter-frequency", "word-search"},
    "cpp": {"gigasecond", "meetup"},
}
LANGS = [("python", "py"), ("javascript", "js"), ("cpp", "cpp")]


def main():
    qs, tr = [], []
    tasks_root = os.path.join(OUT, "code_tasks", "polyglot")
    tests_root = os.path.join(OUT, "truth", "code_tests", "polyglot")
    shutil.rmtree(tasks_root, ignore_errors=True)
    shutil.rmtree(tests_root, ignore_errors=True)
    os.makedirs(tasks_root, exist_ok=True)
    os.makedirs(tests_root, exist_ok=True)
    for lang, prefix in LANGS:
        base = os.path.join(ROOT, lang, "exercises", "practice")
        for name in sorted(os.listdir(base)):
            d = os.path.join(base, name)
            if not os.path.isdir(d) or name in SKIP.get(lang, set()):
                continue
            cfg = json.load(open(os.path.join(d, ".meta", "config.json"), encoding="utf-8"))
            files = cfg.get("files", {})
            sols = files.get("solution", [])
            tests = files.get("test", [])
            if not sols or not tests:
                continue
            tid = f"{prefix}_{name}"
            tdir = os.path.join(tasks_root, tid)
            os.makedirs(tdir, exist_ok=True)
            for fname in sols:
                src = os.path.join(d, fname)
                if os.path.exists(src):
                    shutil.copy2(src, os.path.join(tdir, fname))
            docs = []
            for doc in ("instructions.md", "instructions.append.md", "introduction.md"):
                p = os.path.join(d, ".docs", doc)
                if os.path.exists(p):
                    docs.append(open(p, encoding="utf-8").read().strip())
            with open(os.path.join(tdir, "task.md"), "w", encoding="utf-8") as f:
                f.write(f"# {name} ({lang})\n\n" + "\n\n".join(docs)
                        + f"\n\nEdit the solution file(s) in this directory: {', '.join(sols)}.\n"
                        + "Hidden tests run after submission.\n")
            # hidden tests
            hdir = os.path.join(tests_root, tid)
            os.makedirs(hdir, exist_ok=True)
            for fname in tests:
                src = os.path.join(d, fname)
                if os.path.exists(src):
                    shutil.copy2(src, os.path.join(hdir, fname))
            if lang == "python":
                # some tests import helper modules from their directory
                for fname in os.listdir(d):
                    src = os.path.join(d, fname)
                    if os.path.isfile(src) and fname.endswith(".py") and fname not in sols and fname not in tests:
                        shutil.copy2(src, os.path.join(hdir, fname))
            qs.append({"id": tid, "task_id": tid, "name": name, "language": lang,
                       "task_dir": f"polyglot/tasks/{tid}", "files": sols,
                       "prompt": f"{name} ({lang}): implement {', '.join(sols)} per task.md"})
            tr.append({"id": tid, "task_id": tid, "name": name, "language": lang,
                       "solution_files": sols, "test_files": tests})
    common = os.path.join(tests_root, "_common")
    os.makedirs(common, exist_ok=True)
    # shared catch header from any C++ exercise + JS hidden runner
    src_catch = os.path.join(ROOT, "cpp", "exercises", "practice", "perfect-numbers", "test", "catch.hpp")
    if os.path.exists(src_catch):
        shutil.copy2(src_catch, os.path.join(common, "catch.hpp"))
    for ex in os.listdir(os.path.join(ROOT, "cpp", "exercises", "practice")):
        tm = os.path.join(ROOT, "cpp", "exercises", "practice", ex, "test", "tests-main.cpp")
        if os.path.exists(tm):
            shutil.copy2(tm, os.path.join(common, "tests-main.cpp"))
            break
    runner_src = os.path.join(OUT, "bin", "js_test_runner.mjs")
    if not os.path.exists(runner_src):
        # fall back to cached runner if bin copy is not committed yet
        runner_src = "/tmp/js_runner.mjs"
    if os.path.exists(runner_src):
        shutil.copy2(runner_src, os.path.join(common, "js_runner.mjs"))
    os.makedirs(os.path.join(OUT, "questions"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "truth"), exist_ok=True)
    json.dump(qs, open(os.path.join(OUT, "questions", "questions_polyglot.json"), "w"),
              ensure_ascii=False, indent=2)
    json.dump(tr, open(os.path.join(OUT, "truth", "truth_polyglot.json"), "w"),
              ensure_ascii=False, indent=2)
    from collections import Counter
    print(f"[ok] polyglot: {len(qs)} tasks", Counter(t['language'] for t in tr))


if __name__ == "__main__":
    main()
