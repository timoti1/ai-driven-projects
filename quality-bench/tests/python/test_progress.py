"""Progress loop detector: distinct tool calls must not look like a repetition loop."""
import importlib.util
import json
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
spec = importlib.util.spec_from_file_location("bench_progress", os.path.join(ROOT, "bin", "_progress.py"))
progress = importlib.util.module_from_spec(spec)
spec.loader.exec_module(progress)


class ProgressLoopTests(unittest.TestCase):
    def test_distinct_read_paths_are_distinct_calls(self):
        keys = [progress.tool_key({"toolName": "read", "args": {"path": f"/tasks/x{i}/task.md"}})
                for i in range(10)]
        self.assertEqual(len(set(keys)), 10)

    def test_repeated_thinking_cycle_is_detected(self):
        self.assertEqual(progress.repeating_period(" t= -?" * 200), 6)
        self.assertEqual(progress.repeating_period("a" * 1200), 1)
        self.assertIsNone(progress.repeating_period("abc" * 10))
        self.assertIsNone(progress.repeating_period("".join(f"{i:x}," for i in range(300))))

    def test_same_bash_command_is_one_key(self):
        a = progress.tool_key({"toolName": "bash", "args": {"command": "pwd"}})
        b = progress.tool_key({"toolName": "bash", "args": {"command": "pwd"}})
        self.assertEqual(a, b)
        self.assertNotEqual(a, progress.tool_key({"toolName": "bash", "args": {"command": "ls"}}))

    def test_timeout_placeholder_text_bench(self):
        with tempfile.TemporaryDirectory() as td:
            bdir = os.path.join(td, "bench")
            rdir = os.path.join(td, "run")
            os.makedirs(os.path.join(bdir, "questions"))
            with open(os.path.join(bdir, "questions", "questions_math.json"), "w") as f:
                json.dump([{"id": 10}, {"id": 20}, {"id": 30}], f)
            os.makedirs(rdir)
            with open(os.path.join(rdir, "answers.json"), "w") as f:
                json.dump({"math": {"10": "1"}}, f)
            qid = progress.inject_timeout("math", ["20", "30"], "loop", rdir, bdir)
            self.assertEqual(qid, "20")
            with open(os.path.join(rdir, "answers.json")) as f:
                ans = json.load(f)["math"]
            self.assertEqual(ans["20"], progress.TIMEOUT_ANSWER)
            with open(os.path.join(rdir, ".timeouts_math.json")) as f:
                self.assertEqual(json.load(f)[0]["id"], "20")

    def test_timeout_placeholder_code_bench_marks_done(self):
        with tempfile.TemporaryDirectory() as td:
            bdir = os.path.join(td, "bench")
            rdir = os.path.join(td, "run")
            os.makedirs(os.path.join(bdir, "questions"))
            os.makedirs(os.path.join(rdir, "classeval", "tasks", "ClassEval_0"))
            with open(os.path.join(bdir, "questions", "questions_classeval.json"), "w") as f:
                json.dump([{"id": "ClassEval_0"}], f)
            qid = progress.inject_timeout("classeval", [], "loop", rdir, bdir,
                                          last_sandbox="ClassEval_0")
            self.assertEqual(qid, "ClassEval_0")
            self.assertTrue(os.path.exists(os.path.join(
                rdir, "classeval", "tasks", "ClassEval_0", ".done")))
            with open(os.path.join(rdir, ".timeouts_classeval.json")) as f:
                self.assertEqual(json.load(f)[0]["id"], "ClassEval_0")

    def test_timeout_placeholder_terminal_syncs_stage(self):
        with tempfile.TemporaryDirectory() as td:
            bdir = os.path.join(td, "bench")
            rdir = os.path.join(td, "run")
            stage = os.path.join(td, "stage")
            os.makedirs(os.path.join(bdir, "questions"))
            task_dir = os.path.join(stage, "terminal_hard", "tasks", "terminal_sandboxes_hard", "t1")
            os.makedirs(task_dir)
            with open(os.path.join(bdir, "questions", "questions_terminal_hard.json"), "w") as f:
                json.dump([{"id": "term/t1", "sandbox": "t1"}], f)
            qid = progress.inject_timeout("terminal_hard", [], "idle", rdir, bdir,
                                          stage=stage, last_sandbox="t1")
            self.assertEqual(qid, "t1")
            for path in (os.path.join(rdir, "terminal_hard", "t1.txt"),
                         os.path.join(task_dir, "out.txt")):
                with open(path) as f:
                    self.assertEqual(f.read().strip(), progress.TIMEOUT_ANSWER)


if __name__ == "__main__":
    unittest.main()
