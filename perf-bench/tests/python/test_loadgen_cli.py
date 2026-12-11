"""CLI hammer.py shares engine, config files and results folder with the web UI."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from perfbench import loadgen  # noqa: E402
from tests.python.fake_server import FakeServer  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class LoadGenResolutionTests(unittest.TestCase):
    def test_resolve_target_from_config_and_load_section(self):
        cfg = {"target": {"host": "10.0.0.5", "port": 9000, "model": "m-cfg"},
               "load": {"duration": 30, "concurrency": 4}}
        p = loadgen.resolve_target({}, cfg)
        self.assertEqual(p["host"], "10.0.0.5")
        self.assertEqual(p["port"], 9000)
        self.assertEqual(p["model"], "m-cfg")
        self.assertEqual(p["duration"], 30)
        self.assertEqual(p["concurrency"], 4)

    def test_cli_flags_win_over_config(self):
        cfg = {"target": {"host": "10.0.0.5", "model": "m-cfg"}}
        p = loadgen.resolve_target({"host": "h2", "model": "m2"}, cfg)
        self.assertEqual(p["host"], "h2")
        self.assertEqual(p["model"], "m2")

    def test_placeholder_presets_are_skipped(self):
        cfg = {"target": {"host": "put-host-here", "model": "put-model-id-here"}}
        presets = {"real": {"host": "1.2.3.4", "port": 8080, "model": "real-model"}}
        p = loadgen.resolve_target({}, cfg, presets)
        self.assertEqual(p["host"], "1.2.3.4")
        self.assertEqual(p["model"], "real-model")


class HammerCliTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fake = FakeServer().__enter__()
        cls.tmp = tempfile.TemporaryDirectory()

    @classmethod
    def tearDownClass(cls):
        cls.fake.__exit__(None, None, None)
        cls.tmp.cleanup()

    def _run(self, *args):
        return subprocess.run([sys.executable, os.path.join(ROOT, "hammer.py"), *args],
                              capture_output=True, text=True, timeout=60)

    def test_run_saves_results_to_shared_folder(self):
        out = os.path.join(self.tmp.name, "results")
        cfg = os.path.join(self.tmp.name, "cfg.json")
        with open(cfg, "w", encoding="utf-8") as f:
            json.dump({"target": {"host": "127.0.0.1", "port": self.fake.port,
                                  "model": "fake-model"},
                       "load": {"duration": 1, "max_tokens": 4, "concurrency": 1}}, f)
        p = self._run("--config", cfg, "--out", out)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("ok=", p.stdout)
        runs = [f for f in os.listdir(out) if f.startswith("run-")]
        self.assertEqual(len(runs), 1)
        doc = json.load(open(os.path.join(out, runs[0])))
        self.assertTrue(doc["rows"])
        self.assertEqual(doc["meta"]["mode"], "load")
        self.assertTrue(os.path.isfile(os.path.join(out, "runs.csv")))

    def test_save_config_is_readable_by_config_loader(self):
        target = os.path.join(self.tmp.name, "saved-load.json")
        p = self._run("--save-config", target, "--host", "h1", "--port", "9",
                      "--model", "m1", "--duration", "7", "--no-save")
        self.assertEqual(p.returncode, 0, p.stderr)
        saved = json.load(open(target))
        self.assertEqual(saved["target"], {"host": "h1", "port": 9, "model": "m1"})
        self.assertEqual(saved["load"]["duration"], 7)
        from perfbench import config
        cfg = config.load_config(target)
        self.assertEqual(cfg["target"]["model"], "m1")
        self.assertEqual(loadgen.resolve_target({}, cfg)["duration"], 7)

    def test_no_model_is_rejected(self):
        p = self._run("--host", "127.0.0.1", "--no-save")
        self.assertEqual(p.returncode, 2)
        self.assertIn("no model", p.stderr)


if __name__ == "__main__":
    unittest.main()
