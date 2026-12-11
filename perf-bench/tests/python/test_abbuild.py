import json
import os
import tempfile
import unittest

from perfbench import abbuild

SWAP = {
    "macros": {"bin": "/opt/llama/llama-server"},
    "models": {
        "demo-model": {
            "cmd": "${bin} --model /models/demo.gguf --device ROCm0 -ngl 99 "
                   "--spec-type draft-mtp --spec-draft-n-max 3 --batch-size 2048 "
                   "--ctx-size 4096 --host 0.0.0.0 --port 8080",
            "env": ["CUDA_VISIBLE_DEVICES=", "HIP_VISIBLE_DEVICES=0"],
        },
    },
}


class BuildSpecTest(unittest.TestCase):
    def setUp(self):
        self._load = abbuild.load_swap
        abbuild.load_swap = lambda cfg: SWAP

    def tearDown(self):
        abbuild.load_swap = self._load

    def body(self, **over):
        base = {
            "model": "demo-model", "host": "192.168.1.104", "ssh_user": "timoti",
            "port": 5806, "prompt_tokens": 6000, "ready_timeout": 300,
            "arms": [{"name": "cur"}, {"name": "tuned", "batch_size": 4096,
                      "draft_n_max": 4}],
        }
        base.update(over)
        return base

    def test_spec_shape_and_arm_templates(self):
        spec = abbuild.build_spec(self.body(), {})
        self.assertEqual(spec["endpoint"]["host"], "192.168.1.104")
        self.assertEqual(spec["endpoint"]["model"], "demo-model")
        self.assertEqual(spec["port"], 5806)
        self.assertEqual(len(spec["arms"]), 2)
        arm = spec["arms"][1]
        self.assertIn("--batch-size 4096", arm["args"])
        self.assertIn("--spec-draft-n-max 4", arm["args"])
        self.assertIn("HIP_VISIBLE_DEVICES=0", arm["launch"])
        self.assertIn("--port {port}", arm["launch"])
        self.assertNotIn("--port 8080", arm["launch"])
        self.assertIn("/health", arm["ready"])
        self.assertIn("pkill", arm["teardown"])
        first = spec["arms"][0]
        self.assertNotIn("--batch-size 4096", first["args"])

    def test_base_port_and_host_flags_are_dropped(self):
        spec = abbuild.build_spec(self.body(), {})
        launch = spec["arms"][0]["launch"]
        self.assertNotIn("--port 8080", launch)
        self.assertNotIn("--host 0.0.0.0 --host", launch)

    def test_unknown_model_and_missing_fields(self):
        with self.assertRaises(ValueError):
            abbuild.build_spec(self.body(model="nope"), {})
        with self.assertRaises(ValueError):
            abbuild.build_spec(self.body(model=""), {})
        with self.assertRaises(ValueError):
            abbuild.build_spec(self.body(arms=[{"name": "only"}]), {})

    def test_unknown_arm_parameter_rejected(self):
        body = self.body(arms=[{"name": "a"}, {"name": "b", "bogus": 1}])
        with self.assertRaises(ValueError):
            abbuild.build_spec(body, {})

    def test_model_defaults_from_config(self):
        defs = abbuild.model_defaults({}, "demo-model")
        self.assertEqual(defs["batch_size"], "2048")
        self.assertEqual(defs["spec_type"], "draft-mtp")
        self.assertEqual(defs["draft_n_max"], "3")
        self.assertEqual(defs["ctx_size"], "4096")
        self.assertNotIn("draft_p_min", defs)  # absent flag stays absent
        self.assertEqual(abbuild.model_defaults({}, "nope"), {})

    def test_save_spec_writes_whitelisted_name(self):
        spec = abbuild.build_spec(self.body(), {})
        with tempfile.TemporaryDirectory() as tmp:
            path = abbuild.save_spec({"name": "wizard/1", "spec": spec}, tmp)
            self.assertTrue(path.endswith(os.path.join("ab.wizard-1.json")))
            with open(path, encoding="utf-8") as fh:
                self.assertEqual(json.load(fh)["arms"][1]["name"], "tuned")
            with self.assertRaises(ValueError):
                abbuild.save_spec({"name": "", "spec": spec}, tmp)


if __name__ == "__main__":
    unittest.main()
