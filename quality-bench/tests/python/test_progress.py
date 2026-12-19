"""Progress loop detector: distinct tool calls must not look like a repetition loop."""
import importlib.util
import os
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

    def test_same_bash_command_is_one_key(self):
        a = progress.tool_key({"toolName": "bash", "args": {"command": "pwd"}})
        b = progress.tool_key({"toolName": "bash", "args": {"command": "pwd"}})
        self.assertEqual(a, b)
        self.assertNotEqual(a, progress.tool_key({"toolName": "bash", "args": {"command": "ls"}}))


if __name__ == "__main__":
    unittest.main()
