import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from perfbench import ui_settings  # noqa: E402


class UiSettingsTests(unittest.TestCase):
    def test_defaults_and_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ui.json")
            self.assertEqual(ui_settings.load(path),
                             {"version": 1, "tables": {}, "run_form": {},
                              "load_form": {}, "ab_form": {}})
            saved = ui_settings.save({"tables": {
                "history": {"columns": ["run", "when"], "widths": {"when": 180},
                            "columnOrder": ["when", "run"]},
                "compare": {"columns": ["test", "metric"], "sort": "depth",
                            "order": "desc", "pageSize": 50},
            }}, path)
            self.assertEqual(saved["tables"]["history"]["widths"]["when"], 180)
            self.assertEqual(saved["tables"]["history"]["columnOrder"], ["when", "run"])
            loaded = ui_settings.load(path)
            self.assertEqual(loaded, saved)
            self.assertEqual(loaded["tables"]["compare"]["sort"], "depth")
            self.assertEqual(loaded["tables"]["compare"]["order"], "desc")
            self.assertEqual(loaded["tables"]["compare"]["pageSize"], 50)

    def test_load_form_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "ui.json")
            saved = ui_settings.save({
                "tables": {}, "run_form": {},
                "load_form": {"l-host": "h", "l-poll": "5", "l_model": "m"},
            }, path)
            self.assertEqual(saved["load_form"]["l-poll"], "5")
            self.assertEqual(saved["load_form"]["l_model"], "m")

    def test_invalid_values_are_clamped_or_dropped(self):
        clean = ui_settings.normalize({"tables": {
            "history": {"columns": ["ok", 3, ""], "widths": {"a": 1, "b": 5000, "c": "x"},
                        "columnOrder": ["metric", 7, ""], "pageSize": 5000},
            "bad": "not-an-object",
        }})
        self.assertEqual(clean["tables"]["history"]["columns"], ["ok"])
        self.assertEqual(clean["tables"]["history"]["columnOrder"], ["metric"])
        self.assertEqual(clean["tables"]["history"]["widths"]["a"], 40)
        self.assertEqual(clean["tables"]["history"]["widths"]["b"], 1200)
        self.assertNotIn("c", clean["tables"]["history"]["widths"])
        self.assertNotIn("bad", clean["tables"])
        self.assertNotIn("pageSize", clean["tables"]["history"])


if __name__ == "__main__":
    unittest.main()
