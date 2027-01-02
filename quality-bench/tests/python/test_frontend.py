"""Frontend contract: every CLI option and view feature is present in the UI."""
import os
import shutil
import subprocess
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STATIC = os.path.join(ROOT, "webapp", "static")


def read(*parts):
    with open(os.path.join(STATIC, *parts), encoding="utf-8") as f:
        return f.read()


class FrontendContractTests(unittest.TestCase):
    def setUp(self):
        self.js = read("js", "app.js")
        self.table = read("js", "table.js")
        self.format = read("js", "format.js")
        self.html = read("index.html")
        self.css = read("styles.css")

    def test_run_form_exposes_every_run_sh_option(self):
        for name in ("model", "run_id", "note", "seed", "host", "port", "scheme",
                     "path_prefix", "api_key_env", "provider", "api", "ctx",
                     "temperature", "retries", "resume", "ssh_target",
                     "skip_file_lookup"):
            self.assertTrue(f"name=\"{name}\"" in self.js or f"'{name}'" in self.js
                            or f"field('{name}'" in self.js,
                            f"run form is missing {name}")

    def test_bench_subset_is_a_ui_feature(self):
        self.assertIn('name="benches"', self.js)

    def test_every_view_is_routed(self):
        for route in ("run", "history", "runs", "compare", "report", "tools",
                      "settings", "about"):
            self.assertIn(route, self.html + self.js)
        for nav in ("run", "history", "compare", "report", "tools", "settings", "about"):
            self.assertIn(f'data-nav="{nav}"', self.html)

    def test_live_job_and_tables_are_present(self):
        for marker in ("EventSource", "reattachJob", "DataTable", "mountLive",
                       "scoreRun", "row form-grid", "resetUiSettings",
                       "applyQuestions", "live-bench-progress", "livePanelHtml",
                       "attachDiskRun", "startProgressPolling", "/progress",
                       "refreshDiskLog", "/log", "run-log", "live-resume", "resumeDiskRun",
                       "renderLiveMeta", "setLiveBench", "dashboard-card", "mountDashboard",
                       "renderDashboard", "charts.js", "runName",
                       "!state.dash || state.dashFor !== baseRun"):
            self.assertIn(marker, self.js)
        for marker in ("dt-filter", "dt-footer", "dt-pages", "defaultColumns",
                       "autoFit", "applyWidths", "dt-measure", "dt-wrap"):
            self.assertIn(marker, self.table)
        # default auto-fit keeps headers and cells on one line
        self.assertIn("white-space: nowrap", self.css)
        self.assertIn(".dt-measure", self.css)
        self.assertIn(".data-table td.dt-wrap", self.css)
        # every table shares the drag-to-reorder headers
        for marker in ("orderColumns", "bindColumnDrag", "moveColumn",
                       "dragover", "drop", "dt-dragging", "dt-drop-before",
                       "columnOrder", "draggable=\"true\""):
            self.assertIn(marker, self.table)
        self.assertIn("columnOrder", self.js)

    def test_chart_value_mode_switch(self):
        for marker in ("chartMode", "chart-mode", "live-dash-mode", "setChartMode",
                       "Correct answers", "Time spent", "lineAxis", "mode === 'correct'",
                       "mode === 'time'", "correct total", "cumulative elapsed time"):
            self.assertIn(marker, self.js + read("js", "charts.js"))
        self.assertNotIn("chart-xmode", self.js)
        self.assertNotIn("live-dash-xmode", self.js)
        self.assertNotIn("X values", self.js)
        script = (
            "import {lineChartSvg} from './webapp/static/js/charts.js';"
            "const s=[{name:'m',color:'#000',points:[[1,50],[2,100],[10,80]]}];"
            "const c=lineChartSvg({series:s,segments:[{start:0,end:5,label:'GSM'}],xMax:10,mode:'correct'});"
            "console.log(c.includes('cumulative correct answers'), !c.includes('>100%<'), c.includes('>8<'), c.includes('>10<'), c.match(/class=\"chart-tick\"/g).length);"
        )
        p = subprocess.run(["node", "--input-type=module", "-e", script],
                           cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue(p.stdout.strip().startswith("true true"))

    def test_curve_tooltips_show_elapsed_time_without_overall_word(self):
        for marker in ("curveTimeAt", "getRunTiming", "timeAt", "durationText",
                       "progress · answered", "· cumulative ${spent}", "answeredBefore"):
            self.assertIn(marker, self.js + self.chart if hasattr(self, "chart") else
                          self.js + read("js", "charts.js"))
        charts = read("js", "charts.js")
        self.assertNotIn("overall progress", charts)
        self.assertNotIn("/ overall", charts)

    def test_dashboard_defaults_to_current_run_only(self):
        block = self.js[self.js.index("async function mountDashboard"):]
        block = block[:block.index("\n}\n") + 3]
        self.assertIn("selected: new Set([baseRun])", block)
        self.assertNotIn("dash.candidates.slice(0, 3)", block)
        self.assertIn("dash.selected = new Set([baseRun])", block)

    def test_table_columns_map_nested_fields_for_filters(self):
        # the filter popup lists unique value() results, so every chart/compare
        # column must expose its nested field there (regression: "—" only)
        block = self.js[self.js.index("function compareColumns()"):self.js.index("const store = {")]
        self.assertIn("value: r => r.scores?.[b] ?? null", block)
        self.assertIn("value: r => r.overall_acc ?? null", block)
        self.assertIn("value: r => r.time_s ?? null", block)

    def test_job_starting_buttons_need_an_idle_server(self):
        # every control that starts a job carries data-needs-idle so it can be
        # disabled while a run or job is executing
        for marker in ('id="live-score" data-needs-idle',
                       'id="live-resume" data-needs-idle',
                       'id="verify-go" data-needs-idle',
                       'id="resume-go" data-needs-idle',
                       'id="clean-archive" data-needs-idle',
                       'id="clean-purge" data-needs-idle',
                       'data-prepare="prepare.py" data-needs-idle',
                       'id="verify" data-needs-idle',
                       'id="score" data-needs-idle',
                       'id="resume-run" data-needs-idle',
                       'data-resume="${esc(r.run_name)}" data-needs-idle'):
            self.assertIn(marker, self.js, marker)
        body = self.js[self.js.index("function applyBusyButtons()"):]
        body = body[:body.index("\n}\n") + 3]
        self.assertIn("btn.disabled = busy", body)

    def test_hidden_controls_are_really_hidden(self):
        # author display rules on .btn/.badge must not override the hidden attribute
        self.assertIn('[hidden]{display:none!important}', self.css)
        body = self.js[self.js.index("function finishLive(statusText)"):]
        body = body[:body.index("\n}\n") + 3]
        self.assertIn("cancelBtn.hidden = true", body)
        self.assertIn("refreshDiskLog(runName)", body)
        self.assertIn("refreshFinalProgress(runName)", body)

    def test_resume_uses_current_bench_set(self):
        body = self.js[self.js.index("function resumeBenchKeys()"):]
        body = body[:body.index("\n}\n") + 3]
        self.assertIn("(state.benches || []).map(b => b.key)", body)
        resume = self.js[self.js.index("async function resumeDiskRun()"):]
        resume = resume[:resume.index("\n}\n") + 3]
        self.assertIn("resumeBenchKeys()", resume)
        by_name = self.js[self.js.index("async function resumeRunByName(runName)"):]
        by_name = by_name[:by_name.index("\n}\n") + 3]
        self.assertIn("resumeBenchKeys()", by_name)

    def test_auto_model_refresh_is_silent(self):
        block = self.js[self.js.index("async function refreshModels"):]
        block = block[:block.index("\n}\n") + 3]
        self.assertIn("async function refreshModels(endpoint, manual = false)", block)
        self.assertIn("if (manual) toast(", block)
        self.assertIn("state.modelsKey === key", block)
        self.assertIn("refreshModels(endpointFromForm(), true)", self.js)
        api = self.js[self.js.index("async function api("):]
        api = api[:api.index("\n}\n") + 3]
        self.assertIn("res.status === 403", api)
        self.assertIn("return api(path, opts, true)", api)

    def test_route_reattaches_the_live_panel(self):
        # leaving and returning to the Run page must re-attach by itself
        route = self.js[self.js.index("async function route()"):self.js.index("function notFound()")]
        self.assertIn("detachLive()", route)
        self.assertIn("reattachJob(seq)", route)
        self.assertIn("++state.routeSeq", route)
        body = self.js[self.js.index("async function reattachJob(seq)"):]
        body = body[:body.index("\n}\n") + 3]
        self.assertNotIn("act.recent", body)
        # the live components are mounted on the Run page only
        self.assertIn("if (page !== 'run')", body)
        self.assertIn("ensureLivePanel();\n      return mountLive(job)", body)

    def test_chart_tooltip_keeps_time_on_one_line(self):
        self.assertIn("chart-tip-name", self.js + read("js", "charts.js"))
        self.assertIn(".chart-tip-name", self.css)
        self.assertIn("white-space: nowrap", self.css)
        self.assertIn("max-width: min(720px", self.css)

    def test_styles_are_the_shared_design_tokens(self):
        for token in ("--primary:#2563eb", "--radius:12px", "--sidebar:240px",
                      "Inter", "Manrope", "dt-toolbar", ':root[data-theme="dark"]',
                      "--bg:#11151c", ".chart-band", ".chart-grid"):
            self.assertIn(token, self.css)
        self.assertIn("theme-toggle", self.html + self.js)
        self.assertIn("prefers-color-scheme: dark", self.js)
        # the CLI-output modal is resizable and keeps fixed-width tables unwrapped
        for token in ("resize: both", "white-space: pre;", ".modal-resizable"):
            self.assertIn(token, self.css)
        self.assertIn('class="modal-output"', self.js)
        self.assertIn('class="card modal-card modal-resizable"', self.js)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_app_boots_and_every_route_renders(self):
        """Runtime smoke test: the real app.js against a DOM stub, every route."""
        script = os.path.join(ROOT, "tests", "js", "smoke.mjs")
        p = subprocess.run(["node", script], cwd=ROOT, capture_output=True,
                           text=True, timeout=120)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertEqual(p.stdout.strip(), "OK")

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_column_order_helper(self):
        script = (
            "import {orderColumns} from './webapp/static/js/table.js';"
            "const cols = [{key:'a'},{key:'b'},{key:'c'},{key:'d'}];"
            "console.log(orderColumns(cols, ['c','a']).map(c=>c.key).join(','));"
            "console.log(orderColumns(cols, []).map(c=>c.key).join(','));"
            "console.log(orderColumns(cols, ['x','d','b','a','c']).map(c=>c.key).join(','));"
        )
        p = subprocess.run(["node", "--input-type=module", "-e", script],
                           cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(p.stdout.strip().splitlines(),
                         ["c,a,b,d", "a,b,c,d", "d,b,a,c"])

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_chart_builders(self):
        script = (
            "import {barChartSvg, lineChartSvg, niceTicks} from './webapp/static/js/charts.js';"
            "console.log(niceTicks(1230, 6).join(','));"
            "const svg = barChartSvg({groups:[{label:'MMLU',bars:[{value:80,color:'#2563eb',name:'a',tip:'a 80%'},{value:90,color:'#dc2626',name:'b',tip:'b 90%'}]}]});"
            "console.log((svg.match(/<rect /g)||[]).length, svg.includes('a 80%'));"
            "const line = lineChartSvg({series:[{name:'m',color:'#2563eb',points:[[1,50],[2,75],[10,80]]}],segments:[{start:0,end:5,label:'GSM'},{start:5,end:10,label:'MATH'}],xMax:10});"
            "console.log((line.match(/<polyline/g)||[]).length, line.includes('GSM'), line.includes('chart-guide'));"
            "const segText = line.match(/<text[^>]*>GSM<\\/text>/)[0];"
            "const g = 50, W = 960, R = 16, plotW = W - g - R;"
            "const mid = g + plotW * (2.5 / 10);"
            "console.log(segText.includes('x=\"' + mid.toFixed(1) + '\"') && segText.includes('text-anchor=\"middle\"'));"
            "const bands = barChartSvg({groups:[{label:'A',bars:[{value:10,color:'#000'}]},{label:'B',bars:[{value:20,color:'#000'}]},{label:'C',bars:[{value:30,color:'#000'}]}]});"
            "console.log((bands.match(/class=\"chart-band\"/g)||[]).length);"
            "const lbands = (line.match(/class=\"chart-band\"/g)||[]).length;"
            "console.log(lbands);"
            "const tline = lineChartSvg({series:[{name:'a',color:'#000',points:[[1,50],[10,80]],timeAt:x=>x*10}],segments:[{start:0,end:10,label:'A'}],xMax:10,mode:'time'});"
            "console.log(tline.includes('cumulative elapsed time'), tline.includes('polyline'), tline.includes('questions answered'));"
        )
        p = subprocess.run(["node", "--input-type=module", "-e", script],
                           cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, 0, p.stderr)
        lines = p.stdout.strip().splitlines()
        self.assertEqual(lines[0], "0,250,500,750,1000")
        self.assertEqual(lines[1], "2 true")
        self.assertEqual(lines[2], "1 true true")
        self.assertEqual(lines[3], "true")
        self.assertEqual(lines[4], "1")   # odd bar groups get the band class
        self.assertEqual(lines[5], "1")   # the second bench segment is banded
        self.assertEqual(lines[6], "true true true")

    def test_live_dashboard_curves_can_be_toggled(self):
        for marker in ("live-dash-models", "data-live-curve", "liveDashHidden",
                       "renderLiveDashModels", "paintLiveDash",
                       "qb.live.curves", "ensureLiveDashHidden", "saveLiveDashHidden"):
            self.assertIn(marker, self.js)

    def test_queue_rows_and_detail_show_total_time(self):
        for marker in ("formatDuration", "queueTimeHtml", "updateQueueTimers",
                       "data-queue-start", "data-queue-running", "queue-time",
                       "queueBaseSeconds", "elapsed_s", "queueBase",
                       "Total time", "bench-total", "queueColumns", "run-queue",
                       "state.queueTable", "onQueueListClick"):
            self.assertIn(marker, self.js)
        self.assertIn(".queue-time", self.css)
        self.assertIn(".queue-actions", self.css)
        self.assertIn("label: 'Compactions'", self.js)

    def test_queue_rows_are_reorderable(self):
        for marker in ("/api/queue/reorder", "data-queue-move",
                       "Move earlier", "Move later", "queue-move-btns"):
            self.assertIn(marker, self.js + self.css)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_format_helpers(self):
        script = (
            "import {formatContext, formatSeconds, formatWhen} from './webapp/static/js/format.js';"
            "console.log(formatContext(32768), formatContext(1048576), formatContext(''));"
            "console.log(formatSeconds(12.34), formatSeconds(null));"
            "console.log(formatWhen('2026-12-15T03:06:56+03:00'));"
        )
        p = subprocess.run(["node", "--input-type=module", "-e", script],
                           cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, 0, p.stderr)
        lines = p.stdout.strip().splitlines()
        self.assertEqual(lines[0], "33k 1.0M —")
        self.assertEqual(lines[1], "12.3s —")
        self.assertEqual(lines[2], "2026-12-15 03:06:56")


if __name__ == "__main__":
    unittest.main()
