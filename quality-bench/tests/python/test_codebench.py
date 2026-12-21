"""Hidden-test graders for ClassEval and Polyglot code tasks."""
import json
import os
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sys
sys.path.insert(0, HERE)
import codebench  # noqa: E402
import score  # noqa: E402


class CodeBenchTests(unittest.TestCase):
    def test_classeval_reference_passes_and_missing_done_is_unanswered(self):
        truth = [{"id": "ClassEval_demo", "test": (
            "import unittest\nclass T(unittest.TestCase):\n"
            "    def test_add(self):\n"
            "        self.assertEqual(Adder().add(2, 3), 5)\n"
            "if __name__ == '__main__': unittest.main()\n")}]
        with tempfile.TemporaryDirectory() as td:
            run = os.path.join(td, "run")
            task = os.path.join(run, "classeval", "tasks", "ClassEval_demo")
            os.makedirs(task)
            with open(os.path.join(task, "solution.py"), "w") as f:
                f.write("class Adder:\n    def add(self, a, b):\n        return a + b\n")
            c, n, a, fails = codebench.score_code_bench("classeval", run, truth)
            self.assertEqual((c, n, a), (0, 1, 0))
            open(os.path.join(task, ".done"), "w").close()
            c, n, a, fails = codebench.score_code_bench("classeval", run, truth)
            self.assertEqual((c, n, a, fails), (1, 1, 1, []))

    def test_classeval_wrong_solution_fails(self):
        truth = [{"id": "ClassEval_bad", "test": (
            "import unittest\nclass T(unittest.TestCase):\n"
            "    def test_add(self):\n"
            "        self.assertEqual(Adder().add(2, 3), 5)\n")}]
        with tempfile.TemporaryDirectory() as td:
            task = os.path.join(td, "run", "classeval", "tasks", "ClassEval_bad")
            os.makedirs(task)
            with open(os.path.join(task, "solution.py"), "w") as f:
                f.write("class Adder:\n    def add(self, a, b):\n        return a - b\n")
            open(os.path.join(task, ".done"), "w").close()
            c, n, a, fails = codebench.score_code_bench(
                "classeval", os.path.join(td, "run"), truth)
            self.assertEqual((c, n, a), (0, 1, 1))
            self.assertEqual(fails[0][0], "ClassEval_bad")

    def test_python_polyglot_hidden_test_is_not_in_task_dir(self):
        old_out = codebench.OUT
        with tempfile.TemporaryDirectory() as td:
            bench = os.path.join(td, "bench")
            hidden = os.path.join(bench, "truth", "code_tests", "polyglot", "py_demo")
            os.makedirs(hidden)
            os.makedirs(os.path.join(bench, "truth", "code_tests", "polyglot", "_common"))
            with open(os.path.join(hidden, "demo_test.py"), "w") as f:
                f.write("import unittest\nfrom demo import square\n"
                        "class T(unittest.TestCase):\n"
                        "    def test_square(self): self.assertEqual(square(4), 16)\n")
            task = os.path.join(td, "run", "polyglot", "tasks", "py_demo")
            os.makedirs(task)
            with open(os.path.join(task, "demo.py"), "w") as f:
                f.write("def square(x):\n    return x * x\n")
            open(os.path.join(task, ".done"), "w").close()
            truth = [{"id": "py_demo", "task_id": "py_demo", "name": "demo",
                      "language": "python", "solution_files": ["demo.py"],
                      "test_files": ["demo_test.py"]}]
            codebench.OUT = bench
            try:
                c, n, a, fails = codebench.score_code_bench(
                    "polyglot", os.path.join(td, "run"), truth)
            finally:
                codebench.OUT = old_out
            self.assertEqual((c, n, a, fails), (1, 1, 1, []))


if __name__ == "__main__":
    unittest.main()
