"""Host-side execution graders for ClassEval and Aider Polyglot code tasks."""
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

OUT = os.path.dirname(os.path.abspath(__file__))


def _python_bin():
    venv = os.path.join(OUT, ".benchenv", "bin", "python")
    return venv if os.path.exists(venv) else sys.executable


def _run(cmd, cwd, timeout):
    try:
        proc = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True, timeout=timeout)
        return proc.returncode == 0, proc.stdout
    except subprocess.TimeoutExpired:
        return False, "timeout"
    except OSError as exc:
        return False, f"{type(exc).__name__}: {exc}"


def _grade_classeval(item, task_dir, truth_root):
    sol = os.path.join(task_dir, "solution.py")
    if not os.path.exists(sol):
        return False, "missing solution.py"
    with tempfile.TemporaryDirectory(prefix="qb-classeval-") as td:
        try:
            with open(sol, encoding="utf-8") as f:
                code = f.read()
        except OSError as exc:
            return False, str(exc)
        module = f"test_{item['id']}"
        with open(os.path.join(td, module + ".py"), "w", encoding="utf-8") as f:
            f.write(code + "\n\n" + item.get("test", ""))
        ok, out = _run([_python_bin(), "-m", "unittest", module], td, 15)
        return ok, ("" if ok else out[-400:])


def _grade_polyglot(item, task_dir, truth_root):
    lang = item.get("language")
    tid = item["id"]
    hidden = os.path.join(OUT, "truth", "code_tests", "polyglot", tid)
    common = os.path.join(OUT, "truth", "code_tests", "polyglot", "_common")
    if lang == "python":
        with tempfile.TemporaryDirectory(prefix="qb-py-") as td:
            for src, dst in ((task_dir, td),):
                for name in os.listdir(src):
                    p = os.path.join(src, name)
                    if os.path.isfile(p) and name not in ("task.md", ".done"):
                        shutil.copy2(p, os.path.join(dst, name))
            for name in os.listdir(hidden):
                p = os.path.join(hidden, name)
                if os.path.isfile(p):
                    shutil.copy2(p, os.path.join(td, name))
            modules = [os.path.splitext(f)[0] for f in item.get("test_files", [])
                       if f.endswith(".py")]
            if not modules:
                return False, "no test files"
            ok, out = _run([_python_bin(), "-m", "unittest", *modules], td, 20)
            return ok, ("" if ok else out[-400:])
    if lang == "javascript":
        with tempfile.TemporaryDirectory(prefix="qb-js-") as td:
            for name in os.listdir(task_dir):
                p = os.path.join(task_dir, name)
                if os.path.isfile(p) and name not in ("task.md", ".done"):
                    shutil.copy2(p, os.path.join(td, name))
            spec_names = []
            for fname in item.get("test_files", []):
                p = os.path.join(hidden, fname)
                if not os.path.isfile(p):
                    continue
                spec = open(p, encoding="utf-8").read()
                spec = re.sub(r"(?m)^(\s*)xtest(\s*\()", r"\1test\2", spec)
                spec = re.sub(
                    r"from\s+(['\"])(\./[^'\"]+?)\1",
                    lambda m: f"from {m.group(1)}{m.group(2)}"
                              f"{'' if m.group(2).endswith('.js') else '.js'}{m.group(1)}",
                    spec)
                dst = os.path.join(td, fname)
                with open(dst, "w", encoding="utf-8") as f:
                    f.write(spec)
                spec_names.append(fname)
            if not spec_names:
                return False, "no test files"
            with open(os.path.join(td, "package.json"), "w") as f:
                f.write('{"type":"module"}')
            runner = os.path.join(common, "js_runner.mjs")
            if not os.path.exists(runner):
                return False, "missing js runner"
            ok, out = _run(["node", runner, os.path.join(td, spec_names[0])], td, 30)
            return ok, ("" if ok else out[-400:])
    if lang == "java":
        with tempfile.TemporaryDirectory(prefix="qb-java-") as td:
            for root, dirs, files in os.walk(task_dir):
                dirs[:] = [d for d in dirs if not d.startswith(".") and d != "__pycache__"]
                for name in files:
                    if name in ("task.md", ".done"):
                        continue
                    src = os.path.join(root, name)
                    rel = os.path.relpath(src, task_dir)
                    dst = os.path.join(td, rel)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy2(src, dst)
            for root, dirs, files in os.walk(hidden):
                for name in files:
                    if not name.endswith(".java"):
                        continue
                    src = os.path.join(root, name)
                    rel = os.path.relpath(src, hidden)
                    dst = os.path.join(td, rel)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    text = open(src, encoding="utf-8").read()
                    text = re.sub(r"(?m)^\s*@Disabled(?:\([^\n]*\))?\s*\n?", "", text)
                    with open(dst, "w", encoding="utf-8") as f:
                        f.write(text)
            common_dir = os.path.join(OUT, "vendor", "polyglot")
            cp_jars = [os.path.join(common_dir, j) for j in (
                "junit-platform-console-standalone-1.10.0.jar",
                "assertj-core-3.25.1.jar")]
            if not all(os.path.exists(j) for j in cp_jars):
                return False, "missing java test jars"
            sources = []
            for sub in ("src/main/java", "src/test/java"):
                base = os.path.join(td, sub)
                for root, dirs, files in os.walk(base):
                    for name in files:
                        if name.endswith(".java"):
                            sources.append(os.path.join(root, name))
            if not sources:
                return False, "no java sources"
            classes = os.path.join(td, "classes")
            os.makedirs(classes, exist_ok=True)
            cp = os.pathsep.join(cp_jars)
            ok, out = _run(["javac", "-cp", cp, "-d", classes, *sources], td, 60)
            if not ok:
                return False, "compile: " + out[-300:]
            console = cp_jars[0]
            runtime_cp = os.pathsep.join([classes, *cp_jars])
            ok, out = _run(["java", "-jar", console, "execute", "-cp", runtime_cp,
                            "--scan-class-path", "--details=summary"], td, 60)
            return ok, ("" if ok else out[-400:])
    if lang == "cpp":
        with tempfile.TemporaryDirectory(prefix="qb-cpp-") as td:
            for name in os.listdir(task_dir):
                p = os.path.join(task_dir, name)
                if os.path.isfile(p) and name not in ("task.md", ".done"):
                    shutil.copy2(p, os.path.join(td, name))
            os.makedirs(os.path.join(td, "test"), exist_ok=True)
            shutil.copy2(os.path.join(common, "catch.hpp"), os.path.join(td, "test", "catch.hpp"))
            shutil.copy2(os.path.join(common, "tests-main.cpp"), os.path.join(td, "test", "tests-main.cpp"))
            srcs = [s for s in item.get("solution_files", [])
                    if s.endswith((".cpp", ".cc")) and os.path.exists(os.path.join(td, s))]
            tests = []
            for fname in item.get("test_files", []):
                p = os.path.join(hidden, fname)
                if os.path.isfile(p):
                    shutil.copy2(p, os.path.join(td, fname))
                    if fname.endswith((".cpp", ".cc")):
                        tests.append(fname)
            if not tests:
                return False, "no test files"
            exe = os.path.join(td, "runner")
            cmd = ["g++", "-std=c++17", "-DEXERCISM_RUN_ALL_TESTS",
                   "-I.", "-Itest", *srcs, *tests, "test/tests-main.cpp", "-o", exe]
            ok, out = _run(cmd, td, 60)
            if not ok:
                return False, "compile: " + out[-300:]
            ok, out = _run([exe], td, 15)
            return ok, ("" if ok else out[-400:])
    return False, f"unknown language {lang}"


def score_code_bench(bench, run_dir, truth, workers=4):
    """Return (correct, total, answered, failures) for a code-task benchmark."""
    if bench == "classeval":
        grader = lambda item, td: _grade_classeval(item, td, OUT)
    elif bench == "polyglot":
        grader = lambda item, td: _grade_polyglot(item, td, OUT)
    else:
        raise ValueError(bench)
    total = len(truth)
    jobs = []
    for item in truth:
        tid = item["id"]
        task_dir = os.path.join(run_dir, bench, "tasks", tid)
        if os.path.exists(os.path.join(task_dir, ".done")):
            jobs.append((item, task_dir))
    answered = len(jobs)

    def work(pair):
        item, task_dir = pair
        ok, why = grader(item, task_dir)
        return item["id"], ok, why

    correct = 0
    failures = []
    if jobs:
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, min(workers, len(jobs)))) as ex:
            for tid, ok, why in ex.map(work, jobs):
                if ok:
                    correct += 1
                else:
                    failures.append((tid, why))
    return correct, total, answered, failures
