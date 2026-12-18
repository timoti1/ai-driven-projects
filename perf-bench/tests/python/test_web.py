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
        import perfbench.clients.web.server as server_mod
        cls._real_here = server_mod.HERE
        server_mod.HERE = cls.tmp.name
        cls._real_ui_path = server_mod.ui_settings.default_path()
        server_mod.ui_settings.default_path = lambda: os.path.join(
            cls.tmp.name, "ui-settings.json")
        cls._real_queue_env = os.environ.get("PERF_BENCH_QUEUE")
        os.environ["PERF_BENCH_QUEUE"] = os.path.join(cls.tmp.name, ".run-queue.json")
        os.makedirs(os.path.join(cls.tmp.name, "tests"), exist_ok=True)
        os.makedirs(os.path.join(cls.tmp.name, "presets"), exist_ok=True)
        import glob, shutil
        for src in glob.glob(os.path.join(cls._real_here, "tests", "*.json")):
            shutil.copy(src, os.path.join(cls.tmp.name, "tests", os.path.basename(src)))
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
        import perfbench.clients.web.server as server_mod
        server_mod.HERE = cls._real_here
        server_mod.ui_settings.default_path = cls._real_ui_path
        if cls._real_queue_env is None:
            os.environ.pop("PERF_BENCH_QUEUE", None)
        else:
            os.environ["PERF_BENCH_QUEUE"] = cls._real_queue_env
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
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._req("/api/targets", "PUT", {"presets": {}})
        self.assertEqual(ctx.exception.code, 403)

    def test_presets_round_trip(self):
        code, body, _ = self._req("/api/targets", "PUT",
                                  {"presets": {"box": {"host": "h", "port": 8080}}},
                                  token=True)
        self.assertEqual(code, 200)
        self.assertIn("presets/targets.json", json.loads(body)["saved"])
        _, body, _ = self._req("/api/targets")
        names = [t["name"] for t in json.loads(body)["targets"]]
        self.assertIn("box", names)
        self.assertEqual(self.app.presets["box"]["host"], "h")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._req("/api/targets", "PUT", {"presets": [1]}, token=True)
        self.assertEqual(ctx.exception.code, 400)

    def test_suite_create_edit_delete(self):
        code, body, _ = self._req("/api/suites", "POST",
                                  {"name": "mine", "data": {"description": "d",
                                                            "cases": {"c": {"type": "health"}}}},
                                  token=True)
        self.assertEqual(code, 201)
        self.assertTrue(os.path.isfile(os.path.join(self.tmp.name, "tests", "mine.json")))
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._req("/api/suites", "POST",
                      {"name": "mine", "data": {"cases": {}}}, token=True)
        self.assertEqual(ctx.exception.code, 400)
        code, body, _ = self._req("/api/suites/mine", "PUT",
                                  {"data": {"description": "d2", "cases": {"c": {"type": "prefill"}}}},
                                  token=True)
        self.assertEqual(code, 200)
        _, body, _ = self._req("/api/suites/mine")
        self.assertEqual(json.loads(body)["cases"]["c"]["type"], "prefill")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._req("/api/suites/mine", "PUT", {"data": {"oops": 1}}, token=True)
        self.assertEqual(ctx.exception.code, 400)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._req("/api/suites/..%2Fsecret", "DELETE", {}, token=True)
        self.assertEqual(ctx.exception.code, 404)
        code, body, _ = self._req("/api/suites/mine", "DELETE", {}, token=True)
        self.assertEqual(code, 200)
        self.assertFalse(os.path.exists(os.path.join(self.tmp.name, "tests", "mine.json")))

    def test_config_save_and_secret_unmask(self):
        self.app.cfg = {"api_key": "real-secret", "repeat": 3}
        self.app.config_path = None
        code, body, _ = self._req("/api/config", "PUT",
                                  {"values": {"api_key": "***", "repeat": 5}}, token=True)
        self.assertEqual(code, 200)
        saved = json.loads(body)
        self.assertEqual(saved["saved"], os.path.join(self.tmp.name, "perf-bench.json"))
        on_disk = json.load(open(saved["saved"]))
        self.assertEqual(on_disk["api_key"], "real-secret")
        self.assertEqual(on_disk["repeat"], 5)
        self.assertEqual(saved["values"]["api_key"], "***")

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

    def test_health_and_index_carry_the_assets_fingerprint(self):
        _, body, _ = self._req("/api/health")
        health = json.loads(body)
        self.assertTrue(health.get("assets"))
        _, html, _ = self._req("/")
        self.assertIn(f'name="pb-assets" content="{health["assets"]}"', html)

    def test_ui_settings_roundtrip(self):
        code, body, _ = self._req("/api/ui-settings")
        self.assertEqual(code, 200)
        loaded = json.loads(body)
        self.assertIn("tables", loaded)
        self.assertIn("run_form", loaded)
        self.assertIn("load_form", loaded)

    def test_ab_build_and_save_endpoints(self):
        from perfbench import abbuild
        swap = {"macros": {"bin": "/opt/llama/llama-server"},
                "models": {"demo": {"cmd": "${bin} --model /m.gguf --port 8080",
                                    "env": ["HIP_VISIBLE_DEVICES=0"]}}}
        real = abbuild.load_swap
        abbuild.load_swap = lambda cfg: swap
        try:
            form = {"model": "demo", "host": "10.0.0.5", "ssh_user": "u",
                    "port": 5806,
                    "arms": [{"name": "a"}, {"name": "b", "batch_size": 4096}]}
            code, body, _ = self._req("/api/ab/build", "POST", form, token=True)
            self.assertEqual(code, 200)
            spec = json.loads(body)["spec"]
            self.assertEqual(len(spec["arms"]), 2)
            code, body, _ = self._req("/api/ab/save", "POST",
                                      {"name": "webgen", "spec": spec}, token=True)
            self.assertEqual(code, 200)
            self.assertTrue(os.path.exists(json.loads(body)["saved"]))
            _, body, _ = self._req("/api/ab/specs")
            names = [s["name"] for s in json.loads(body)["specs"]]
            self.assertIn("ab.webgen.json", names)
            _, body, _ = self._req("/api/ab/defaults?model=demo")
            self.assertEqual(json.loads(body)["defaults"], {})
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                self._req("/api/ab/defaults")
            self.assertEqual(ctx.exception.code, 400)
        finally:
            abbuild.load_swap = real

    def test_ui_settings_run_form_roundtrip(self):
        code, body, _ = self._req("/api/ui-settings", "POST",
                                  {"tables": {}, "run_form": {
                                      "host": "h", "repeat": 3,
                                      "tests": ["full"], "api_key": "secret",
                                      "bad": {"nested": 1}}},
                                  token=True)
        self.assertEqual(code, 200)
        saved = json.loads(body)["run_form"]
        self.assertEqual(saved["host"], "h")
        self.assertEqual(saved["repeat"], 3)
        self.assertEqual(saved["tests"], ["full"])
        self.assertNotIn("api_key", saved)
        self.assertNotIn("bad", saved)
        _, body, _ = self._req("/api/ui-settings")
        self.assertEqual(json.loads(body)["run_form"]["host"], "h")

    def test_ui_settings_load_form_roundtrip(self):
        code, body, _ = self._req("/api/ui-settings", "POST",
                                  {"tables": {}, "run_form": {},
                                   "load_form": {"l-host": "h", "l_model": "m",
                                                 "api_key": "secret"}},
                                  token=True)
        self.assertEqual(code, 200)
        saved = json.loads(body)["load_form"]
        self.assertEqual(saved["l-host"], "h")
        self.assertNotIn("api_key", saved)
        payload = {"tables": {"compare": {"columns": ["test", "metric"],
                                          "widths": {"metric": 140}}}}
        code, body, _ = self._req("/api/ui-settings", "POST", payload, token=True)
        self.assertEqual(code, 200)
        code, body, _ = self._req("/api/ui-settings")
        saved = json.loads(body)
        self.assertEqual(saved["tables"]["compare"]["columns"], ["test", "metric"])
        self.assertEqual(saved["tables"]["compare"]["widths"]["metric"], 140)

    def _queue_state(self):
        _, body, _ = self._req("/api/queue")
        return json.loads(body)

    def _wait_item(self, item_id, states=("done", "failed"), timeout=10):
        deadline = time.time() + timeout
        while time.time() < deadline:
            item = next((i for i in self._queue_state()["items"] if i["id"] == item_id), None)
            if item and item["state"] in states:
                return item
            time.sleep(0.05)
        self.fail(f"queue item {item_id} did not reach {states}: {self._queue_state()}")

    def _queue_payload(self, tag="qt"):
        return {"targets": [f"127.0.0.1:{self.fake.port}"], "model": "fake-model",
                "tests": ["health"], "tag": tag}

    def test_queue_add_persists_and_hides_request(self):
        from perfbench import runqueue
        payload = {**self._queue_payload("qtag"), "api_key": "super-secret"}
        allowed = self.app.allow_literal_key
        self.app.allow_literal_key = True
        try:
            code, body, _ = self._req("/api/queue/add", "POST", {"run": payload}, token=True)
        finally:
            self.app.allow_literal_key = allowed
        self.assertEqual(code, 200)
        data = json.loads(body)
        item = data["item"]
        self.assertEqual(item["state"], "queued")
        self.assertEqual(item["model"], "fake-model")
        self.assertIn("127.0.0.1", item["target"])
        self.assertEqual(item["tests"], ["health"])
        self.assertEqual(item["tag"], "qtag")
        self.assertNotIn("request", item)
        self.assertNotIn("super-secret", body)
        self.assertNotIn("api_key", body)
        self.assertTrue(os.path.isfile(os.environ["PERF_BENCH_QUEUE"]))
        with open(os.environ["PERF_BENCH_QUEUE"], encoding="utf-8") as f:
            stored = json.load(f)
        self.assertEqual(stored["items"][0]["request"]["api_key"], "super-secret")
        state = self._queue_state()
        self.assertEqual([i["id"] for i in state["items"]], [item["id"]])
        code, body, _ = self._req("/api/queue/remove", "POST", {"id": item["id"]}, token=True)
        self.assertTrue(json.loads(body)["removed"])
        self.assertFalse(self._queue_state()["items"])

    def test_queue_start_runs_items_one_by_one(self):
        ids = []
        for tag in ("q1", "q2"):
            code, body, _ = self._req("/api/queue/add", "POST",
                                      {"run": self._queue_payload(tag)}, token=True)
            self.assertEqual(code, 200)
            ids.append(json.loads(body)["item"]["id"])
        code, body, _ = self._req("/api/queue/start", "POST", {}, token=True)
        self.assertEqual(code, 202)
        res = json.loads(body)
        self.assertTrue(res["started"])
        self.assertTrue(res["job"]["job_id"])
        # only one benchmark runs at a time; the second waits in the queue
        first = self._wait_item(ids[0])
        self.assertEqual(first["state"], "done", first)
        self.assertEqual(first["health_ok"], 1)
        second = next(i for i in self._queue_state()["items"] if i["id"] == ids[1])
        self.assertEqual(second["state"], "queued")
        self.assertTrue(self._queue_state()["active"])
        # the backend worker picks the next item once the bench is idle
        self.app.queue_tick()
        second = self._wait_item(ids[1])
        self.assertEqual(second["state"], "done", second)
        self.app.queue_tick()
        self.assertFalse(self._queue_state()["active"])
        code, body, _ = self._req("/api/queue/clear", "POST", {}, token=True)
        self.assertEqual(code, 200)
        self.assertFalse(json.loads(body)["items"])

    def test_queue_worker_starts_armed_item_and_active_endpoint(self):
        from perfbench import runqueue
        code, body, _ = self._req("/api/queue/add", "POST",
                                  {"run": self._queue_payload("armed")}, token=True)
        item_id = json.loads(body)["item"]["id"]
        runqueue.arm(True)
        # no worker thread in this test: a tick plays its role
        self.app.queue_tick()
        item = self._wait_item(item_id)
        self.assertEqual(item["state"], "done", item)
        self.app.queue_tick()
        self.assertFalse(self._queue_state()["active"])
        _, body, _ = self._req("/api/active")
        active = json.loads(body)
        self.assertFalse(active["busy"])
        self.assertIsNone(active["job"])
        self.assertIn("queue", active)
        self._req("/api/queue/clear", "POST", {}, token=True)

    def test_queue_start_empty_is_rejected(self):
        self._req("/api/queue/clear", "POST", {}, token=True)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._req("/api/queue/start", "POST", {}, token=True)
        self.assertEqual(ctx.exception.code, 400)

    def test_models(self):
        code, body, _ = self._req(f"/api/models?host=127.0.0.1&port={self.fake.port}")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["models"][0]["id"], "fake-model")


if __name__ == "__main__":
    unittest.main()
