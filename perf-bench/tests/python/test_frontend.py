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
        with open(os.path.join(ROOT, "perfbench", "clients", "web", "static",
                               "styles.css"), encoding="utf-8") as f:
            self.css = f.read()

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
        for marker in ("dt-filter", "dt-footer", "dt-pages", "autoFit",
                       "applyWidths", "dt-measure", "dt-wrap"):
            self.assertIn(marker, self.table)
        # every DataTable header can be dragged to reorder columns (persisted)
        for marker in ("orderColumns", "bindColumnDrag", "moveColumn",
                       "dragover", "drop", "dt-dragging", "dt-drop-before",
                       "columnOrder", 'draggable="true"'):
            self.assertIn(marker, self.table)
        self.assertIn("columnOrder", self.js)
        # default column auto-fit keeps headers and cells on one line
        self.assertIn("white-space: nowrap", self.css)
        self.assertIn(".dt-measure", self.css)
        self.assertIn(".data-table td.dt-wrap", self.css)

    def test_table_preferences_and_compare_controls_are_present(self):
        for marker in ("resetUiSettings", "DataTable", "label:",
                       "DETAIL_METRIC_COLS", "DETAIL_ROW_COLS",
                       "DETAIL_TIME_COL", "DETAIL_MODEL_COL", "parseDetailAttrs",
                       "detailAttrColumns", "detail_attrs",
                       "#f-l-host", "#f-ab-reps", "row form-grid"):
            self.assertIn(marker, self.js)

    def test_live_rows_table_is_configurable(self):
        for marker in ("LIVE_ROW_COLS", "LIVE_ROW_DEFAULTS", "mountLiveRows",
                       "'started'", "'finished'", "key: 'model'"):
            self.assertIn(marker, self.js)
        self.assertIn("defaultColumns", self.table)
        # the test column and the data attribute are gone from the live table
        live = self.js[self.js.index("const LIVE_ROW_COLS"):self.js.index("const LIVE_ROW_DEFAULTS")]
        self.assertNotIn("key: 'test'", live)
        self.assertIn("'model', 'phase'", self.js)

    def test_live_charts_are_present(self):
        for marker in ("charts.js", "lineChartSvg", "barChartSvg", "attachLineHover",
                       "renderCharts", "chart-kind", "perf-chart", "perf-chart-legend",
                       "chartRows", "Cumulative", "Timeline", "Bars",
                       "first_token_s", "decode_tps", "prefill_tps"):
            self.assertIn(marker, self.js if marker != "charts.js" else self.js)
        self.assertIn(".chart-svg", self.css)
        self.assertIn(".chart-legend", self.css)
        self.assertIn("--chart-grid", self.css)

    def test_live_rows_go_into_the_table(self):
        # rows emitted by the run are appended to the live DataTable
        self.assertIn("state.liveTable.rows.push(row)", self.js)
        self.assertNotIn("$('#live-rows')", self.js)

    def test_ab_wizard_and_live_results(self):
        for marker in ("AB_ARM_PARAMS", "readAbForm",
                       "/api/ab/build", "/api/ab/save", "saveAbForm",
                       "reattachAb", "AB_ROW_COLS", "mountAbLive",
                       "/api/ab/models", "/api/ab/defaults", "f-ab-model",
                       "fillArmDefaults", "abDefaultName",
                       "drawAbChart", "ab-chart", "ab-legend", "abChartPts",
                       "abArmFields", "queueAbFormSave",
                       "checkAssetsVersion", "assets-hint", "pb-assets"):
            self.assertIn(marker, self.js)

    def test_run_form_persistence_and_reattach(self):
        for marker in ("saveRunForm", "applyRunForm", "run_form",
                       "reattachLive", "state.liveJobId"):
            self.assertIn(marker, self.js)

    def test_server_run_queue_is_present(self):
        for marker in ("add-queue", "queue-card", "queue-list", "renderRunQueue",
                       "loadRunQueue", "addToQueue", "queueItemLabel",
                       "queueItemState", "/api/queue/add", "/api/queue/start",
                       "/api/queue/clear", "/api/queue/remove"):
            self.assertIn(marker, self.js, marker)
        for marker in ("refreshBusy", "applyBusyButtons", "refreshToken",
                       "/api/active", "data-needs-idle", "queue-row"):
            self.assertIn(marker, self.js + self.css, marker)
        self.assertIn(".queue-row", self.css)
        with open(os.path.join(ROOT, "perfbench", "clients", "web", "server.py"),
                  encoding="utf-8") as f:
            server = f.read()
        for marker in ("runqueue", 'parts == ["queue"]', 'parts == ["active"]',
                       "queue_add", "queue_start", "active_state",
                       "start_queue_worker", "queue_tick", "start_queue_batch"):
            self.assertIn(marker, server, marker)

    def test_load_generator_metrics_and_persistence(self):
        for marker in ("HAMMER_COLS", "mountHammerTable", "startHammerLive",
                       "reattachHammer", "saveLoadForm", "load_form",
                       "draft_acc_pct", "l-poll"):
            self.assertIn(marker, self.js)

    def test_filter_popover_is_scrollable(self):
        self.assertIn(".dt-filter-options", self.css)
        for token in ("dt-drop-after", "dt-dragging", "cursor: grab",
                      ".btn[disabled]"):
            self.assertIn(token, self.css)
        self.assertIn("overflow-y: auto", self.css)

    def test_headers_are_sortable(self):
        self.assertIn('th[data-dt-sort]', self.table)
        self.assertIn('aria-sort', self.table)
        self.assertIn('dt-sort-ind', self.table)
        self.assertIn('aria-hidden', self.table)
        self.assertIn('.data-table th.sortable', self.css)
        self.assertIn('cursor: pointer', self.css)

    def test_history_detail_and_compare_charts(self):
        for marker in ("renderChartInto", "renderCompareCharts", "compareKeyLabel",
                       "detail-chart-kind", "detail-chart-legend", "detail-chart",
                       "cmp-chart-kind", "cmp-chart-metric", "cmp-chart-legend",
                       "compare-charts", ".../rows?limit=5000" if False else "/rows?limit=5000"):
            self.assertIn(marker, self.js, marker)
        self.assertIn("renderCompareCharts(r)", self.js)
        self.assertIn("detailDraw()", self.js)
        # detail charts reuse the same renderer as the live Run page
        self.assertIn("renderChartInto($('#detail-chart')", self.js)
        self.assertIn("lineChartSvg", self.js)
        self.assertIn("barChartSvg", self.js)

    def test_dark_theme_toggle_and_tokens(self):
        for token in (':root[data-theme="dark"]', "--bg:#11151c", "color-scheme:dark"):
            self.assertIn(token, self.css)
        self.assertIn('id="theme-toggle"', self.html)
        for marker in ("THEME_KEY", "applyTheme", "initTheme", "prefers-color-scheme: dark"):
            self.assertIn(marker, self.js)
        self.assertIn("toast-bad", self.js)

    def test_no_external_assets(self):
        self.assertNotIn("http://", self.html)
        self.assertNotIn("https://", self.html)
        self.assertIn('src="js/app.js"', self.html)

    def test_csp_compatible_script(self):
        self.assertNotIn("<script>", self.html)


if __name__ == "__main__":
    unittest.main()
