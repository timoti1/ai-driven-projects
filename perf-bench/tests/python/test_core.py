import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from perfbench import options, plan, summary  # noqa: E402
from perfbench.clients import HERE  # noqa: E402
from perfbench.clients.cli import build_parser  # noqa: E402


class CoreTests(unittest.TestCase):
    def test_registry_matches_parser(self):
        parser = build_parser()
        flags = {a for action in parser._actions for a in action.option_strings}
        for o in options.OPTIONS:
            self.assertIn(o.flag, flags)

    def test_schema_has_every_option(self):
        names = {o["name"] for g in options.schema()["groups"] for o in g["options"]}
        self.assertEqual(names, {o.name for o in options.OPTIONS})

    def test_defaults(self):
        p = plan.build({"targets": ["local"], "model": "m", "tests": ["health"],
                        "out": "/tmp/pb-test-out"}, {}, {"local": {"host": "127.0.0.1"}},
                       root=HERE)
        self.assertEqual(p.targets[0]["base"], "http://127.0.0.1:8080")
        self.assertEqual(p.params["repeat"], 3)
        self.assertEqual(p.params["depths"], [1024, 8192, 32768])
        self.assertEqual(p.suites[0].name, "health")
        self.assertEqual(p.out_dir, "/tmp/pb-test-out")

    def test_lists_accept_strings_or_arrays(self):
        self.assertEqual(options.parse_int_list("1,2,3"), [1, 2, 3])
        self.assertEqual(options.parse_int_list([4, 5]), [4, 5])
        self.assertEqual(options.parse_list("health,decode"), ["health", "decode"])

    def test_structured_target(self):
        p = plan.build({"targets": [{"host": "h", "port": 1, "model": "x"}],
                        "tests": ["health"]}, {}, {}, root=HERE)
        self.assertEqual(p.targets[0]["model"], "x")
        self.assertEqual(p.targets[0]["base"], "http://h:1")

    def test_missing_target_is_plan_error(self):
        with self.assertRaises(plan.PlanError):
            plan.build({}, {}, {}, root=HERE)

    def test_pivot(self):
        rows = [
            {"test": "t", "phase": "decode", "depth": 1024, "metric": "decode_tps",
             "value": 10, "tag": "a", "model": "m", "run_id": "1"},
            {"test": "t", "phase": "decode", "depth": 1024, "metric": "decode_tps",
             "value": 12, "tag": "a", "model": "m", "run_id": "1"},
            {"test": "t", "phase": "decode", "depth": 1024, "metric": "decode_tps",
             "value": 20, "tag": "b", "model": "m", "run_id": "2"},
        ]
        p = summary.pivot(rows, group_by="tag,model")
        self.assertEqual(len(p["labels"]), 2)
        cell = p["keys"][0]["cells"][0]
        self.assertEqual(cell["median"], 11)
        self.assertEqual(cell["n"], 2)
        self.assertIn("**", p["markdown"])


if __name__ == "__main__":
    unittest.main()
