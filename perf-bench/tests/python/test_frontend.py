import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from perfbench import options  # noqa: E402


class FrontendContractTests(unittest.TestCase):
    def setUp(self):
        path = os.path.join(ROOT, "perfbench", "clients", "web", "static", "js", "app.js")
        with open(path, encoding="utf-8") as f:
            self.js = f.read()
        with open(os.path.join(ROOT, "perfbench", "clients", "web", "static",
                               "js", "table.js"), encoding="utf-8") as f:
            self.table = f.read()
        with open(os.path.join(ROOT, "perfbench", "clients", "web", "static",
                               "index.html"), encoding="utf-8") as f:
            self.html = f.read()

    def test_run_form_exposes_every_option(self):
        # dry_run is represented by the Preview plan button, which calls /api/plan.
        for o in options.OPTIONS:
            if o.name in ("dry_run", "targets"):
                continue
            self.assertTrue(f"name=\"{o.name}\"" in self.js or f"'{o.name}'" in self.js,
                            f"web form is missing {o.name}")

    def test_history_features_are_present(self):
        for marker in ("HISTORY_COLUMNS", "historical", "DataTable", "Settings"):
            self.assertIn(marker, self.js if marker != "Settings" else self.html + self.js)
        for marker in ("dt-filter", "dt-footer", "dt-pages"):
            self.assertIn(marker, self.table)

    def test_table_preferences_and_compare_controls_are_present(self):
        for marker in ("resetUiSettings", "DataTable", "label:",
                       "DETAIL_METRIC_COLS", "DETAIL_ROW_COLS",
                       "#f-l-host", "#f-ab-reps", "row form-grid"):
            self.assertIn(marker, self.js)

    def test_no_external_assets(self):
        self.assertNotIn("http://", self.html)
        self.assertNotIn("https://", self.html)
        self.assertIn('src="js/app.js"', self.html)

    def test_csp_compatible_script(self):
        self.assertNotIn("<script>", self.html)


if __name__ == "__main__":
    unittest.main()
