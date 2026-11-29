import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tests.python.fake_server import FakeServer  # noqa: E402


class TuiTests(unittest.TestCase):
    def test_plain_mode_runs_and_saves(self):
        with FakeServer() as fs, tempfile.TemporaryDirectory() as d:
            script = (f"set targets 127.0.0.1:{fs.port}\n"
                      "set model fake-model\nset tests health\n"
                      f"set out {d}\nrun\nquit\n")
            p = subprocess.run([sys.executable, "tui.py", "--plain"], cwd=ROOT,
                               input=script, capture_output=True, text=True,
                               timeout=60)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("completed", p.stdout)
            self.assertTrue(any(f.startswith("run-") for f in os.listdir(d)))
            self.assertTrue(os.path.isfile(os.path.join(d, "runs.csv")))


if __name__ == "__main__":
    unittest.main()
