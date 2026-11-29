import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from perfbench import options  # noqa: E402


class FrontendContractTests(unittest.TestCase):
    def setUp(self):
        path = os.path.join(ROOT, "perfbench", "clients", "web", "static", "js", "app.js")
        self.js = open(path, encoding="utf-8").read()
        self.html = open(os.path.join(ROOT, "perfbench", "clients", "web", "static",
                                      "index.html"), encoding="utf-8").read()

    def test_run_form_exposes_every_option(self):
        # dry_run is represented by the Preview plan button, which calls /api/plan.
        for o in options.OPTIONS:
            if o.name == "dry_run":
                continue
            self.assertTrue(f"name=\"{o.name}\"" in self.js or f"'{o.name}'" in self.js,
                            f"web form is missing {o.name}")

    def test_no_external_assets(self):
        self.assertNotIn("http://", self.html)
        self.assertNotIn("https://", self.html)
        self.assertIn('src="js/app.js"', self.html)

    def test_csp_compatible_script(self):
        self.assertNotIn("<script>", self.html)


if __name__ == "__main__":
    unittest.main()
