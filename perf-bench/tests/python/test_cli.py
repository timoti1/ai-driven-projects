import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run(*args, cwd=ROOT):
    return subprocess.run([sys.executable, "bench.py", *args], cwd=cwd,
                          capture_output=True, text=True, timeout=30)


class CliTests(unittest.TestCase):
    def test_no_args_prints_usage_and_exits_2(self):
        p = run()
        self.assertEqual(p.returncode, 2)
        self.assertIn("usage: bench.py", p.stdout)
        self.assertIn("Nothing to test", p.stdout)

    def test_list_tests(self):
        p = run("--list-tests")
        self.assertEqual(p.returncode, 0)
        for name in ("health", "prefill", "decode", "kv-cache", "spec-decode", "full"):
            self.assertIn(name + ":", p.stdout)

    def test_list_targets(self):
        p = run("--list-targets")
        self.assertEqual(p.returncode, 0)
        self.assertIn("local:", p.stdout)

    def test_dry_run_legacy_shape(self):
        p = run("--host", "127.0.0.1", "--port", "9", "--model", "m",
                "--tests", "health", "--dry-run")
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        self.assertEqual(data["out"], "results")
        self.assertEqual(data["targets"][0]["base"], "http://127.0.0.1:9")
        self.assertEqual(data["suites"], ["health"])

    def test_config_file_precedence(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = os.path.join(d, "cfg.json")
            with open(cfg, "w", encoding="utf-8") as f:
                json.dump({"target": {"host": "10.0.0.1", "port": 1234, "model": "cfg-model"},
                           "tests": ["health"], "tag": "nightly"}, f)
            p = run("--config", cfg, "--dry-run")
            self.assertEqual(p.returncode, 0, p.stderr)
            data = json.loads(p.stdout)
            self.assertEqual(data["targets"][0]["host"], "10.0.0.1")
            self.assertEqual(data["targets"][0]["model"], "cfg-model")
            self.assertEqual(data["tag"], "nightly")

    def test_config_top_level_host_is_used(self):
        with tempfile.TemporaryDirectory() as d:
            cfg = os.path.join(d, "cfg.json")
            with open(cfg, "w", encoding="utf-8") as f:
                json.dump({"host": "10.0.0.2", "port": 1235, "model": "cfg-model",
                           "tests": ["health"]}, f)
            p = run("--config", cfg, "--dry-run")
            self.assertEqual(p.returncode, 0, p.stderr)
            data = json.loads(p.stdout)
            self.assertEqual(data["targets"][0]["host"], "10.0.0.2")
            self.assertEqual(data["targets"][0]["port"], 1235)

    def test_invalid_suite_exits_2(self):
        p = run("--host", "127.0.0.1", "--model", "m", "--tests", "nope", "--dry-run")
        self.assertEqual(p.returncode, 2)
        self.assertIn("test suite not found", p.stderr)


if __name__ == "__main__":
    unittest.main()


class CliIntegrationTests(unittest.TestCase):
    def test_health_run_writes_results(self):
        from tests.python.fake_server import FakeServer
        with FakeServer() as fs, tempfile.TemporaryDirectory() as d:
            p = run("--host", "127.0.0.1", "--port", str(fs.port),
                    "--model", "fake-model", "--tests", "health", "--out", d,
                    "--repeat", "1")
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("Saved", p.stdout)
            self.assertTrue(any(f.startswith("run-") for f in os.listdir(d)))
            self.assertTrue(os.path.isfile(os.path.join(d, "runs.csv")))

    def test_summarize_csv(self):
        with tempfile.TemporaryDirectory() as d:
            csv_path = os.path.join(d, "runs.csv")
            with open(csv_path, "w", encoding="utf-8") as f:
                f.write("ts,tag,run_id,target,model,test,phase,depth,metric,value\n")
                f.write("t,t,r,http://x,m,t/d,decode,1,decode_tps,10\n")
            p = subprocess.run([sys.executable, "summarize.py", "--csv", csv_path,
                                "--out", os.path.join(d, "summary.md")],
                               cwd=ROOT, capture_output=True, text=True, timeout=30)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("decode_tps", p.stdout)
            self.assertTrue(os.path.isfile(os.path.join(d, "summary.md")))
