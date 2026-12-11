import glob
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from perfbench import history, plan, runner, util  # noqa: E402
from perfbench.clients import HERE  # noqa: E402
from perfbench.reporting import CollectingReporter  # noqa: E402
from tests.python.fake_server import FakeServer  # noqa: E402


class ModelLaunchParamsTests(unittest.TestCase):
    """util.model_launch_params reads selected flags from llama-swap configs."""

    def test_parses_selected_flags_in_order(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "config.yml")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(
                    "models:\n  m1:\n    name: m1\n    cmd: >-\n      llama-server"
                    " --model /x.gguf --spec-type draft-mtp --spec-draft-n-max 3"
                    " --batch-size 1024 --ubatch-size 512 --ctx-size 130000"
                    " --parallel 1 --temp 0.6 --threads 8\n")
            self.assertEqual(
                util.model_launch_params(d, "m1"),
                ["draft=draft-mtp", "max-n=3", "batch=1024", "ubatch=512"])
            self.assertEqual(util.model_launch_params(d, "missing"), [])

    def test_accepts_file_and_missing_dir(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(util.model_launch_params("", "m1"), [])
            self.assertEqual(
                util.model_launch_params(os.path.join(d, "nope.yml"), "m1"), [])


class RunnerTests(unittest.TestCase):
    def test_health_run_end_to_end(self):
        with FakeServer() as fs, tempfile.TemporaryDirectory() as d:
            p = plan.build({"targets": [f"127.0.0.1:{fs.port}"], "model": "fake-model",
                            "tests": ["health"], "out": d}, {}, {}, root=HERE)
            rep = CollectingReporter()
            result = runner.execute(p, rep, client="test")
            self.assertEqual(result["status"], "completed")
            self.assertGreaterEqual(len(result["rows"]), 1)
            self.assertTrue(os.path.isfile(result["json"]))
            self.assertTrue(os.path.isfile(result["csv"]))
            entries, warnings = history.History([d]).scan()
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]["status"], "completed")
            self.assertEqual(entries[0]["metrics"].get("health_ok"), 1)

    def test_prefill_decode_rows(self):
        with FakeServer() as fs, tempfile.TemporaryDirectory() as d:
            p = plan.build({"targets": [f"127.0.0.1:{fs.port}"], "model": "fake-model",
                            "tests": ["prefill", "decode"], "out": d,
                            "pp_sizes": [8], "depths": [8], "repeat": 1}, {}, {},
                           root=HERE)
            result = runner.execute(p, CollectingReporter(), client="test")
            metrics = {r["metric"] for r in result["rows"]}
            self.assertIn("prefill_tps", metrics)
            self.assertIn("decode_tps", metrics)

    def test_rows_carry_started_and_finished(self):
        with FakeServer() as fs, tempfile.TemporaryDirectory() as d:
            p = plan.build({"targets": [f"127.0.0.1:{fs.port}"], "model": "fake-model",
                            "tests": ["prefill"], "out": d,
                            "pp_sizes": [8], "repeat": 1}, {}, {}, root=HERE)
            result = runner.execute(p, CollectingReporter(), client="test")
            for row in result["rows"]:
                self.assertTrue(row["started_at"])
                self.assertTrue(row["finished_at"])
                self.assertLessEqual(row["started_at"], row["finished_at"])

    def test_failed_run_is_saved_to_history(self):
        with FakeServer() as fs, tempfile.TemporaryDirectory() as d:
            suite = os.path.join(d, "broken-suite.json")
            with open(suite, "w", encoding="utf-8") as f:
                f.write(json.dumps({"cases": {"bad": {"type": "no-such-type"}}}))
            p = plan.build({"targets": [f"127.0.0.1:{fs.port}"], "model": "fake-model",
                            "tests": [suite], "out": d, "repeat": 1}, {}, {},
                           root=HERE)
            with self.assertRaises(SystemExit):
                runner.execute(p, CollectingReporter(), client="test")
            entries, warnings = history.History([d]).scan()
            self.assertEqual(warnings, [])
            self.assertEqual(len(entries), 1)
            self.assertEqual(entries[0]["status"], "failed")
            self.assertFalse(glob.glob(os.path.join(d, ".job-*.jsonl")))


if __name__ == "__main__":
    unittest.main()
