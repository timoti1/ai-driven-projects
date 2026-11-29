import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from perfbench import history, results  # noqa: E402


def row(value=10, tag="t"):
    return {"ts": "2026-01-01T00:00:00", "tag": tag, "run_id": "ignored",
            "target": "http://x:1", "model": "m", "test": "health/ping",
            "phase": "health", "depth": 0, "metric": "health_ok", "value": value,
            "detail": "spread=2.0%", "repeat": 1}


class ResultTests(unittest.TestCase):
    def test_unique_run_id_and_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            first = results.new_run_id(d)
            results.save([row()], d, "t", first)
            second = results.new_run_id(d)
            self.assertNotEqual(first, second)
            _, csv = results.save([row(11)], d, "t", second)
            self.assertTrue(os.path.isfile(csv))
            with open(csv, encoding="utf-8") as f:
                self.assertTrue(f.readline().startswith("ts,tag,run_id"))

    def test_history_nested_legacy_and_malformed(self):
        with tempfile.TemporaryDirectory() as d:
            root = os.path.join(d, "results")
            nested = os.path.join(root, "fusion")
            os.makedirs(nested)
            results.save([row()], root, "top", "r1")
            results.save([row(1)], nested, "nested", "r2")
            legacy = {"run_id": "old", "tag": "legacy", "rows": [row(2)]}
            with open(os.path.join(root, "run-old.json"), "w", encoding="utf-8") as f:
                json.dump(legacy, f)
            with open(os.path.join(root, "run-broken.json"), "w", encoding="utf-8") as f:
                f.write("{")
            h = history.History([root])
            entries, warnings = h.scan()
            ids = {(e["root"], e["run_id"]) for e in entries}
            self.assertIn(("results", "r1"), ids)
            self.assertIn(("results/fusion", "r2"), ids)
            self.assertIn(("results", "old"), ids)
            self.assertTrue(any("broken" in w["path"] for w in warnings))
            entry, doc = h.get("results/fusion", "r2")
            self.assertEqual(entry["tag"], "nested")
            self.assertEqual(len(doc["rows"]), 1)
            listing = h.list(limit=10)
            self.assertEqual(listing["total"], 3)

    def test_existing_bytes_are_not_modified(self):
        with tempfile.TemporaryDirectory() as d:
            root = os.path.join(d, "results")
            os.makedirs(root)
            results.save([row()], root, "t", "r1")
            path = os.path.join(root, "run-r1.json")
            with open(path, "rb") as f:
                before = f.read()
            h = history.History([root])
            h.scan()
            h.get("results", "r1")
            h.list()
            with open(path, "rb") as f:
                after = f.read()
            self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
