import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from perfbench import history, plan, runner  # noqa: E402
from perfbench.clients import HERE  # noqa: E402
from perfbench.reporting import CollectingReporter  # noqa: E402
from tests.python.fake_server import FakeServer  # noqa: E402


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


if __name__ == "__main__":
    unittest.main()
