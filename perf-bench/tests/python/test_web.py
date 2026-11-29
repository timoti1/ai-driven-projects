import json
import os
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from perfbench.clients.web.server import App, Handler  # noqa: E402
from tests.python.fake_server import FakeServer  # noqa: E402


class Server(ThreadingHTTPServer):
    daemon_threads = True


class WebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fake = FakeServer().__enter__()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.app = App({}, None, [cls.tmp.name],
                      ui_settings_path=os.path.join(cls.tmp.name, "ui-settings.json"))
        cls.httpd = Server(("127.0.0.1", 0), Handler)
        cls.httpd.app = cls.app
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.fake.__exit__(None, None, None)
        cls.tmp.cleanup()

    def _req(self, path, method="GET", body=None, token=False, headers=None):
        data = json.dumps(body).encode() if body is not None else None
        h = dict(headers or {})
        if body is not None:
            h["Content-Type"] = "application/json"
        if token:
            h["X-Perf-Bench-Token"] = self.app.token
        req = urllib.request.Request(self.base + path, data=data, headers=h, method=method)
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read().decode(), dict(r.headers)

    def test_options_and_targets(self):
        code, body, _ = self._req("/api/options")
        self.assertEqual(code, 200)
        self.assertIn("defaults", json.loads(body))
        code, body, _ = self._req("/api/targets")
        self.assertEqual(code, 200)

    def test_mutations_need_token(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._req("/api/plan", "POST", {"targets": ["x"]})
        self.assertEqual(ctx.exception.code, 403)

    def test_plan_and_run_and_history(self):
        payload = {"targets": [f"127.0.0.1:{self.fake.port}"],
                   "model": "fake-model", "tests": ["health"]}
        code, body, _ = self._req("/api/plan", "POST", payload, token=True)
        self.assertEqual(code, 200)
        plan = json.loads(body)
        self.assertIn("targets", plan)
        code, body, _ = self._req("/api/runs", "POST", payload, token=True)
        self.assertEqual(code, 202)
        job = json.loads(body)
        for _ in range(100):
            _, jbody, _ = self._req(f"/api/jobs/{job['job_id']}")
            state = json.loads(jbody)
            if state["status"] in ("completed", "failed", "cancelled", "partial"):
                break
            time.sleep(0.05)
        self.assertEqual(state["status"], "completed", state)
        _, body, _ = self._req("/api/runs")
        runs = json.loads(body)["runs"]
        self.assertTrue(runs)
        run = runs[0]
        code, body, _ = self._req(f"/api/runs/{run['root']}/{run['run_id']}")
        self.assertEqual(code, 200)
        detail = json.loads(body)
        self.assertIn("pivot", detail)
        code, body, _ = self._req(f"/api/runs/{run['root']}/{run['run_id']}/export?format=csv")
        self.assertIn("ts,tag,run_id", body)
        code, body, _ = self._req(f"/api/jobs/{job['job_id']}/events")
        self.assertIn("event: done", body)

    def test_unknown_field_and_literal_key_are_rejected(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._req("/api/plan", "POST", {"targets": ["x"], "bogus": 1}, token=True)
        self.assertEqual(ctx.exception.code, 400)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._req("/api/plan", "POST",
                      {"targets": ["x"], "api_key": "secret"}, token=True)
        self.assertEqual(ctx.exception.code, 400)

    def test_nested_history_through_api(self):
        from perfbench import results
        nested = os.path.join(self.tmp.name, "fusion")
        os.makedirs(nested, exist_ok=True)
        results.save([{"tag": "nested", "run_id": "n1", "target": "http://x",
                       "model": "m", "test": "health/ping", "phase": "health",
                       "depth": 0, "metric": "health_ok", "value": 1}],
                     nested, "nested", "n1")
        _, body, _ = self._req("/api/runs?limit=100")
        runs = json.loads(body)["runs"]
        nested_run = next(r for r in runs if r["run_id"] == "n1")
        self.assertIn("fusion", nested_run["root"])
        code, body, _ = self._req(f"/api/runs/{nested_run['root']}/n1")
        self.assertEqual(code, 200)

    def test_config_returns_effective_defaults(self):
        from perfbench.clients.web.server import App
        with tempfile.TemporaryDirectory() as d:
            app = App({"target": {"host": "192.168.1.104", "port": 5908,
                                  "model": "from-config"}, "tests": ["health"]},
                      None, [d])
            cfg = app.public_config()
            self.assertEqual(cfg["defaults"]["host"], "192.168.1.104")
            self.assertEqual(cfg["defaults"]["port"], 5908)
            self.assertEqual(cfg["defaults"]["model"], "from-config")
            self.assertEqual(cfg["defaults"]["tests"], ["health"])
            app2 = App({"host": "192.168.1.104", "port": 5908, "model": "cfg-model",
                        "tests": ["health"]}, None, [d])
            cfg2 = app2.public_config()
            self.assertEqual(cfg2["defaults"]["host"], "192.168.1.104")
            self.assertEqual(cfg2["defaults"]["model"], "cfg-model")

    def test_ui_settings_roundtrip(self):
        code, body, _ = self._req("/api/ui-settings")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["tables"], {})
        payload = {"tables": {"compare": {"columns": ["test", "metric"],
                                          "widths": {"metric": 140}}}}
        code, body, _ = self._req("/api/ui-settings", "POST", payload, token=True)
        self.assertEqual(code, 200)
        code, body, _ = self._req("/api/ui-settings")
        saved = json.loads(body)
        self.assertEqual(saved["tables"]["compare"]["columns"], ["test", "metric"])
        self.assertEqual(saved["tables"]["compare"]["widths"]["metric"], 140)

    def test_models(self):
        code, body, _ = self._req(f"/api/models?host=127.0.0.1&port={self.fake.port}")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["models"][0]["id"], "fake-model")


if __name__ == "__main__":
    unittest.main()
