"""Web backend tests: store, jobs plumbing and the HTTP API."""
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

from webapp import config, jobs, runqueue, store  # noqa: E402
from webapp.server import App, Handler, Server  # noqa: E402


class StoreTests(unittest.TestCase):
    def test_benches_match_the_fixed_sample(self):
        rows = store.benches()
        self.assertEqual([b["key"] for b in rows], store.BENCH_KEYS)
        for row in rows:
            self.assertEqual(row["questions"], row["truth"])
            self.assertGreater(row["questions"], 0)

    def test_safe_model_matches_run_sh(self):
        self.assertEqual(store.safe_model("nvidia/nemotron:free"),
                         "nvidia-nemotron-free")

    def test_resolve_run_id(self):
        name, run_id = store.resolve_run("a/b", "")
        self.assertEqual(name, f"a-b_{run_id}")
        self.assertRegex(run_id, r"^\d{8}-\d{6}$")

    def test_progress_status(self):
        entry = store.run_progress(store.known_runs()[0])
        self.assertEqual(entry["total"], sum(b["questions"] for b in store.benches()))
        self.assertIn(entry["status"], {"raw", "partial", "complete"})

    def test_question_rows_are_limited(self):
        rows, total = store.question_rows(store.known_runs()[0], "mmlu", limit=5)
        self.assertLessEqual(len(rows), 5)
        self.assertEqual(total, 100)

    def test_humaneval_counts_entry_points_not_extra_helpers(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "m_he"
        rd = os.path.join(store.RUNS, run)
        os.makedirs(rd)
        try:
            # HumanEval/38 prompt includes a given helper before the target;
            # a top-level helper def must not count as an extra answer
            with open(os.path.join(rd, "solutions.py"), "w") as f:
                f.write("def encode_cyclic(s):\n    pass\n\ndef decode_cyclic(s):\n    pass\n")
            counts = store.answered_counts(run)
            self.assertEqual(counts["humaneval"], 1)
            rows, total = store.question_rows(run, "humaneval")
            self.assertEqual(total, 30)
            row38 = next(r for r in rows if r["id"] == "HumanEval/38")
            self.assertEqual(row38["entry_point"], "decode_cyclic")
            self.assertTrue(row38["answered"])
            rows, _ = store.question_rows(run, "humaneval", only_missing=True)
            self.assertEqual(len(rows), 29)
            self.assertNotIn("HumanEval/38", [r["id"] for r in rows])
            progress = store.run_progress(run)
            self.assertLessEqual(progress["per_bench"]["humaneval"]["answered"], 30)
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_code_task_progress_extends_curve_and_invalidates_cache(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "m_code_curve"
        base = os.path.join(store.RUNS, run, "classeval", "tasks")
        for tid in ("ClassEval_0", "ClassEval_2"):
            os.makedirs(os.path.join(base, tid))
        try:
            open(os.path.join(base, "ClassEval_0", ".done"), "w").close()
            c1 = store.curve_data(run)
            self.assertEqual(c1["answered"], 1)
            self.assertEqual(c1["pending"], 1)
            self.assertEqual(c1["overall_acc"], None)
            self.assertEqual(c1["points"], [[1, 0.0]])
            self.assertIn("ClassEval", [b["label"] for b in c1["benches"]])
            open(os.path.join(base, "ClassEval_2", ".done"), "w").close()
            c2 = store.curve_data(run)
            self.assertIsNot(c2, c1)
            self.assertEqual(c2["answered"], 2)
            self.assertEqual(c2["pending"], 2)
            self.assertEqual(c2["points"], [[1, 0.0], [2, 0.0]])
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_prefixed_arc_answers_count_in_curve(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "m_arc_prefix"
        rd = os.path.join(store.RUNS, run)
        os.makedirs(rd)
        try:
            truth = {str(t["id"]): str(t["answer"]) for t in store._load_bench_file("truth", "arc")}
            ids = [str(q["id"]) for q in store._load_bench_file("questions", "arc")][:2]
            with open(os.path.join(rd, "answers.json"), "w") as f:
                json.dump({"arc": {f"ARC-Challenge_tr_{ids[0]}": truth[ids[0]],
                                   f"ARC-Challenge_va_{ids[1]}": truth[ids[1]]}}, f)
            curve = store.curve_data(run)
            self.assertEqual(curve["answered"], 2)
            self.assertEqual(curve["correct"], 2)
            self.assertEqual([b["bench"] for b in curve["benches"]], ["arc"])
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_code_task_progress_counts_done_markers(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "m_code"
        os.makedirs(os.path.join(store.RUNS, run, "classeval", "tasks", "ClassEval_0"))
        try:
            open(os.path.join(store.RUNS, run, "classeval", "tasks", "ClassEval_0", ".done"), "w").close()
            counts = store.answered_counts(run)
            self.assertEqual(counts["classeval"], 1)
            rows, total = store.question_rows(run, "classeval", limit=5)
            self.assertEqual(total, 86)
            self.assertTrue(rows[0]["answered"])
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_progress_snapshot_reads_the_run_dir(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "m_run1"
        rd = os.path.join(store.RUNS, run)
        os.makedirs(rd)
        mmlu_ids = [str(q["id"]) for q in store._load_bench_file("questions", "mmlu")]
        try:
            with open(os.path.join(rd, "answers.json"), "w") as f:
                json.dump({"mmlu": {qid: "A" for qid in mmlu_ids[:3]}}, f)
            with open(os.path.join(rd, "pi_stream_mmlu.jsonl"), "w") as f:
                f.write("")
            snap = store.progress_snapshot(run, ["mmlu", "gsm8k"], active=True)
            self.assertEqual(snap["overall"], {"answered": 3, "total": 200,
                                              "percent": 1.5})
            self.assertEqual(snap["current"]["bench"], "mmlu")
            self.assertEqual(snap["current"]["answered"], 3)
            self.assertEqual(snap["current"]["total"], 100)
            self.assertEqual((snap["index"], snap["of"]), (1, 2))
            # a finished bench hands over to the next incomplete one
            with open(os.path.join(rd, "answers.json"), "w") as f:
                json.dump({"mmlu": {qid: "A" for qid in mmlu_ids}}, f)
            snap = store.progress_snapshot(run, ["mmlu", "gsm8k"], active=True)
            self.assertEqual(snap["overall"]["answered"], 100)
            self.assertEqual(snap["current"]["bench"], "gsm8k")
            self.assertEqual(snap["current"]["answered"], 0)
            self.assertEqual(snap["index"], 2)
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_log_tail_prefers_run_log_then_the_event_stream(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "m_run1"
        rd = os.path.join(store.RUNS, run)
        os.makedirs(rd)
        try:
            with open(os.path.join(rd, "pi_stream_mmlu.jsonl"), "w") as f:
                f.write(json.dumps({"type": "tool_execution_start", "toolName": "bash",
                                    "args": {"command": "ls -la"}}) + "\n")
                f.write(json.dumps({"type": "message_end", "message": {
                    "role": "assistant",
                    "content": [{"type": "text", "text": "reading batch"}]}}) + "\n")
                f.write("not json\n")
            log = store.log_tail(run)
            self.assertEqual(log["source"], "pi_stream_mmlu.jsonl")
            self.assertEqual(log["lines"], ["-> bash: ls -la", "reading batch"])
            with open(os.path.join(rd, "run.log"), "w") as f:
                f.write("line one\nline two\nline three\n")
            log = store.log_tail(run, limit=2)
            self.assertEqual(log["source"], "run.log")
            self.assertEqual(log["lines"], ["line two", "line three"])
            empty = store.log_tail("no_such_run")
            self.assertEqual(empty, {"run_name": "no_such_run", "source": "none",
                                     "lines": []})
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_parked_partial_run_offers_resume(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "my-model_20261215-120000"
        rd = os.path.join(store.RUNS, run)
        os.makedirs(rd)
        try:
            mmlu_id = str(store._load_bench_file("questions", "mmlu")[0]["id"])
            with open(os.path.join(rd, "answers.json"), "w") as f:
                json.dump({"mmlu": {mmlu_id: "A"}}, f)
            with open(os.path.join(rd, "run_meta.json"), "w") as f:
                json.dump({"model": "my-model", "seed": "1234",
                           "benches": "mmlu,gsm8k"}, f)
            snap = store.recent_partial_run()
            self.assertIsNotNone(snap)
            self.assertEqual(snap["run_name"], run)
            self.assertEqual(snap["status"], "partial")
            self.assertIsNone(snap["current"])       # not running: no current bench
            self.assertEqual(snap["overall"], {"answered": 1, "total": 200,
                                              "percent": 0.5})
            self.assertEqual((snap["model"], snap["run_id"]),
                             ("my-model", "20261215-120000"))
            self.assertTrue(snap["resume"])
            self.assertEqual(snap["benches"], ["mmlu", "gsm8k"])
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_curve_and_dashboard_read_the_answers(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "m_curve"
        rd = os.path.join(store.RUNS, run)
        os.makedirs(rd)
        try:
            truth = {str(t["id"]): str(t["answer"]) for t in store._load_bench_file("truth", "mmlu")}
            ids = [str(q["id"]) for q in store._load_bench_file("questions", "mmlu")][:2]
            with open(os.path.join(rd, "answers.json"), "w") as f:
                json.dump({"mmlu": {ids[0]: truth[ids[0]], ids[1]: "__wrong__"}}, f)
            curve = store.curve_data(run)
            self.assertIs(store.curve_data(run), curve)   # cached while unchanged
            self.assertEqual(curve["answered"], 2)
            self.assertEqual(curve["correct"], 1)
            self.assertEqual(curve["points"], [[1, 100.0], [2, 50.0]])
            self.assertEqual(curve["benches"][0]["bench"], "mmlu")
            self.assertEqual((curve["benches"][0]["start"], curve["benches"][0]["end"]),
                             (1, 2))
            self.assertEqual(curve["benches"][0]["acc"], 50.0)
            self.assertNotIn("humaneval", [b["bench"] for b in curve["benches"]])
            # a new answer invalidates the cache
            with open(os.path.join(rd, "answers.json"), "w") as f:
                json.dump({"mmlu": {ids[0]: truth[ids[0]]}}, f)
            fresh = store.curve_data(run)
            self.assertNotEqual(fresh["answered"], 2)
            self.assertEqual(fresh["answered"], 1)
            runs = store.dashboard_runs([run])
            self.assertEqual(len(runs), 1)
            self.assertEqual(runs[0]["benches"]["mmlu"]["acc"], 100.0)
            self.assertEqual(runs[0]["overall_acc"], 100.0)
            self.assertEqual(store.dashboard_runs(["no-such-run"]), [])
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_launch_params_are_read_from_llama_swap_config(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "model_params", os.path.join(os.path.dirname(HERE), "bin",
                                         "_model_params.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        cfg = '''macros:
  rdna-boosts: /opt/llama.cpp/build/bin/llama-server

models:
  llama-model:
    cmd: >-
      ${rdna-boosts}
      --model /models/M.gguf
      --ctx-size 90000
      --spec-type draft-dflash
      --spec-draft-model /models/DFlash2-Q4_K_M.gguf
      --spec-draft-n-max 5
      -ctk q4_0
      -ctv q4_0
      -ctkd q4_0
      -ctvd q4_0
      -c? 1
      --temp 0.6
      --top_k 20
      --reasoning-effort low
      --reasoning-budget 4096
      --no-reasoning-preserve
      --jinja
    env:
    - HIP_VISIBLE_DEVICES=0
  mtp-model:
    cmd: ${rdna-boosts} -m /m/M.gguf -c 200000 -ctk q8_0 -ctv q4_0 -md /m/mtp-draft.gguf --spec-type draft-mtp --spec-draft-n-max 3 --reasoning-effort low --reasoning-budget 4092
'''
        p = mod.extract("llama-model", cfg)
        self.assertEqual(p["engine"], "llama-server")
        self.assertEqual(p["ctx"], 90000)
        self.assertEqual(p["kv"], "q4_0/q4_0")
        self.assertEqual(p["draft_kv"], "q4_0/q4_0")
        self.assertEqual(p["spec"], "draft-dflash")
        self.assertEqual(p["draft_tokens"], 5)
        self.assertEqual(p["draft_model"], "DFlash2-Q4_K_M")
        self.assertEqual(p["reasoning_effort"], "low")
        self.assertEqual(p["reasoning_budget"], 4096)
        self.assertFalse(p["reasoning_preserve"])
        self.assertTrue(p["jinja"])
        self.assertEqual((p["temp"], p["top_k"]), (0.6, 20))
        self.assertNotIn("mtp", p)
        m = mod.extract("mtp-model", cfg)
        self.assertTrue(m["mtp"])
        self.assertEqual(m["spec"], "draft-mtp")
        self.assertEqual(m["draft_tokens"], 3)
        self.assertEqual(m["kv"], "q8_0/q4_0")
        # engine-wrapper entry resolves through the engine JSON
        engine_json = os.path.join(tempfile.mkdtemp(), "engine.json")
        with open(engine_json, "w") as f:
            json.dump({"exe": "/opt/engine/bin/strata",
                       "args": ["--max-context", "200000", "--kv", "int8",
                                "--spec", "4", "--mtp", "/m/mtp-rt",
                                "--kv-resident", "20480"]}, f)
        wrapped = cfg + ("  strata-model:\n    cmd: >-\n      /usr/bin/python server.py"
                         f" --config {engine_json}\n")
        w = mod.extract("strata-model", wrapped)
        self.assertEqual((w["engine"], w["ctx"], w["kv"]), ("strata", 200000, "int8"))
        strata_reasoning = cfg + ("  strata-reasoning:\n    cmd: >-\n      /opt/strata"
                                  " --model /m/M.gguf --reasoning high --temp 0.6 --top-p 0.95\n")
        sr = mod.extract("strata-reasoning", strata_reasoning)
        self.assertEqual((sr["reasoning_effort"], sr["temp"], sr["top_p"]),
                         ("high", 0.6, 0.95))
        self.assertEqual((w["spec"], w["draft_tokens"], w["mtp"]), ("mtp", 4, True))
        self.assertEqual(w["kv_resident"], 20480)

    def test_resume_info_comes_from_the_manifest(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "my-model_20261216-010000"
        rd = os.path.join(store.RUNS, run)
        os.makedirs(rd)
        try:
            with open(os.path.join(rd, "run_meta.json"), "w") as f:
                json.dump({"model": "my-model", "seed": "1234",
                           "context_size": "131072",
                           "benches": "gsm8k,mmlu"}, f)
            gsm_id = str(store._load_bench_file("questions", "gsm8k")[0]["id"])
            with open(os.path.join(rd, "answers.json"), "w") as f:
                json.dump({"gsm8k": {gsm_id: "1"}}, f)
            info = store.resume_info(run)
            self.assertEqual(info["model"], "my-model")
            self.assertEqual(info["run_id"], "20261216-010000")
            self.assertEqual(info["seed"], "1234")
            self.assertEqual(info["ctx"], "131072")
            self.assertEqual(info["benches"], ["gsm8k", "mmlu"])
            self.assertTrue(info["resumable"])
            detail = store.run_detail(run)
            self.assertEqual(detail["resume"], info)
            self.assertEqual(detail["status"], "partial")
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_run_entry_exposes_recorded_params(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "p_run1"
        os.makedirs(os.path.join(store.RUNS, run))
        os.makedirs(store.META)
        params = {"engine": "llama-server", "kv": "q4_0/q4_0", "spec": "draft-dflash",
                  "draft_tokens": 5, "reasoning_effort": "low", "reasoning_budget": 4096}
        with open(os.path.join(store.META, f"meta_{run}.json"), "w") as f:
            json.dump({"context_size": "90000", "params": params}, f)
        try:
            entry = store.run_entry(run)
            self.assertEqual(entry["params"], params)
            self.assertEqual(store.run_detail(run)["params"], params)
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_scored_results_backfill_missing_answers_and_times(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "m_scored"
        os.makedirs(os.path.join(store.RUNS, run))
        os.makedirs(store.RESULTS)
        with open(os.path.join(store.RESULTS, f"results_{run}.json"), "w") as f:
            json.dump({"model": run, "per_benchmark": {
                "TermHard": {"correct": 50, "total": 50, "acc": 100.0, "time_s": 270.6},
                "MMLU": {"correct": 92, "total": 100, "acc": 92.0, "time_s": 357.3}},
                "overall": {"correct": 142, "total": 150, "acc": 94.67, "time_s": 627.9}}, f)
        try:
            entry = store.run_entry(run)
            self.assertEqual(entry["per_bench"]["terminal_hard"]["answered"], 50)
            self.assertEqual(entry["per_bench"]["mmlu"]["answered"], 92)
            self.assertEqual(entry["times"]["terminal_hard"], 270.6)
            self.assertEqual(entry["times"]["mmlu"], 357.3)
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_live_compactions_counts_appended_events_once(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS
        store.RUNS = tmp
        try:
            rd = os.path.join(tmp, "r_live")
            os.makedirs(rd)
            path = os.path.join(rd, "pi_stream_mmlu.jsonl")
            with open(path, "w") as f:
                f.write('{"type":"message"}\n')
            self.assertEqual(store.live_compactions("r_live"), 0)
            with open(path, "a") as f:
                f.write('{"type":"compaction_start"}\n')
            self.assertEqual(store.live_compactions("r_live"), 1)
            self.assertEqual(store.live_compactions("r_live"), 1)
            with open(path, "a") as f:
                f.write('{"type":"compaction_start"}\n')
            self.assertEqual(store.live_compactions("r_live"), 2)
        finally:
            store.RUNS = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_math_equivalence_is_reused(self):
        self.assertTrue(store._equal(bench="math", mine="1/4", expected="\\frac{1}{4}"))
        self.assertFalse(store._equal(bench="mmlu", mine="A", expected="B"))

    def test_compare_and_report_shape(self):
        for row in store.compare_rows():
            self.assertIn("MMLU", row["scores"])
        for item in store.report_data():
            self.assertIn("overall", item)


class QueueStoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.saved = os.environ.get("QUALITY_BENCH_QUEUE")
        os.environ["QUALITY_BENCH_QUEUE"] = os.path.join(self.tmp, "queue.json")

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("QUALITY_BENCH_QUEUE", None)
        else:
            os.environ["QUALITY_BENCH_QUEUE"] = self.saved
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_items_are_persisted_and_private_fields_hidden(self):
        item = runqueue.add({"model": "m1", "note": "n", "api_key": "secret"})
        self.assertEqual(item["state"], "queued")
        saved = runqueue.state()
        self.assertEqual(len(saved["items"]), 1)
        self.assertNotIn("request", saved["items"][0])
        with open(os.environ["QUALITY_BENCH_QUEUE"], encoding="utf-8") as f:
            raw = f.read()
        self.assertIn("secret", raw)          # stored on disk, only the public view strips it
        with self.assertRaises(ValueError):
            runqueue.add({"note": "no model"})

    def test_running_items_cannot_be_removed_and_clear_keeps_them(self):
        a = runqueue.add({"model": "a"})
        b = runqueue.add({"model": "b"})
        runqueue.update(a["id"], state="running", run_name="a_run")
        self.assertFalse(runqueue.remove(a["id"]))
        self.assertEqual([i["id"] for i in runqueue.running_items()], [a["id"]])
        self.assertTrue(runqueue.remove(b["id"]))
        self.assertEqual([i["id"] for i in runqueue.state()["items"]], [a["id"]])
        runqueue.arm(True)
        self.assertTrue(runqueue.needs_start() is False)   # nothing queued left
        runqueue.update(a["id"], state="failed")
        runqueue.finish_batch_if_done()
        self.assertFalse(runqueue.state()["active"])
        self.assertEqual(runqueue.clear()["items"], [])

    def test_begin_run_adopts_existing_item_or_adds_new(self):
        failed = runqueue.add({"model": "m", "run_id": "r1"})
        runqueue.update(failed["id"], state="failed", run_name="m_r1",
                        error="interrupted", finished="old")
        adopted = runqueue.begin_run({"model": "m", "run_id": "r1", "resume": True},
                                     "m_r1", "r1")
        self.assertEqual(adopted["id"], failed["id"])
        self.assertEqual(adopted["state"], "running")
        self.assertEqual(adopted["error"], "")
        self.assertEqual(adopted["finished"], "")
        fresh = runqueue.begin_run({"model": "n", "note": "new"}, "n_r2", "r2")
        self.assertEqual(fresh["state"], "running")
        self.assertEqual(len(runqueue.state()["items"]), 2)
        self.assertEqual(runqueue.state()["items"][0]["state"], "running")

    def test_resume_accumulates_only_active_time(self):
        item = runqueue.add({"model": "m", "run_id": "r1"})
        runqueue.update(item["id"], state="failed", run_name="m_r1",
                        started="2026-12-22T21:00:00+03:00",
                        finished="2026-12-22T22:00:00+03:00", error="interrupted")
        resumed = runqueue.begin_run({"model": "m", "run_id": "r1", "resume": True},
                                     "m_r1", "r1")
        self.assertEqual(resumed["elapsed_s"], 3600.0)
        self.assertNotEqual(resumed["started"], "2026-12-22T21:00:00+03:00")
        self.assertEqual(resumed["finished"], "")
        runqueue.update(item["id"], state="failed",
                        started="2026-12-22T23:00:00+03:00",
                        finished="2026-12-22T23:30:00+03:00")
        again = runqueue.mark_running(item["id"])
        self.assertEqual(again["elapsed_s"], 5400.0)
        self.assertEqual(again["finished"], "")
        self.assertNotEqual(again["started"], "2026-12-22T23:00:00+03:00")


class RunScriptTests(unittest.TestCase):
    def test_run_log_is_written_directly_not_through_a_pipe(self):
        # a web-server restart closes the caller's pipe; a tee on stdout would die of
        # SIGPIPE and take run.sh with it, so the log goes straight to the file
        root = os.path.dirname(HERE)
        with open(os.path.join(root, "run.sh"), encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("> >(tee", text)
        self.assertIn('exec > "$LOG_TMP" 2>&1', text)
        self.assertIn('exec >> "$RUNDIR/run.log" 2>&1', text)
        self.assertIn("tail -n +1 -f", text)
        self.assertIn("stdbuf -oL tail -n +1 -f", text)
        self.assertIn("MIRROR_PID", text)
        # never rename a log file held open by tail (broken entry on 9p mounts)
        self.assertNotIn('mv -f "$LOG_TMP"', text)


class ConfigTests(unittest.TestCase):
    def test_defaults_and_ui_settings_roundtrip(self):
        path = os.path.join(tempfile.mkdtemp(), "ui.json")
        data = {"version": 1, "tables": {"x": {"columns": ["a"], "pageSize": 30,
                                                "columnOrder": ["b", "a", 5]}},
                "run_form": {"host": "h", "api_key": "secret"}}
        saved = config.save_ui_settings(data, path)
        self.assertEqual(saved["tables"]["x"]["columnOrder"], ["b", "a"])
        self.assertEqual(saved["run_form"], {"host": "h"})
        self.assertEqual(config.load_ui_settings(path), saved)
        with self.assertRaises(ValueError):
            config.normalize_ui([])


class JobTests(unittest.TestCase):
    def test_subprocess_job_streams_logs(self):
        manager = jobs.JobManager()
        job = manager.start("test", "run-x", [sys.executable, "-c",
                                              "print('hello')"], dict(os.environ))
        job.thread.join(20)
        self.assertEqual(job.status, "completed")
        self.assertTrue(any(e["type"] == "log" for e in job.events))

    def test_busy_job_is_rejected(self):
        manager = jobs.JobManager()
        manager.start("test", "r1", [sys.executable, "-c",
                                     "import time; time.sleep(1)"], dict(os.environ))
        with self.assertRaises(jobs.JobBusy):
            manager.start("test", "r2", [sys.executable, "-c", "pass"], dict(os.environ))

    def test_bench_progress_is_parsed(self):
        manager = jobs.JobManager()
        job = manager.start("test", "r", [sys.executable, "-c",
                                          "print('=== [2/10] bench=gsm8k (100 questions)')"],
                            dict(os.environ))
        job.thread.join(20)
        self.assertEqual(job.progress["bench"], "gsm8k")
        self.assertEqual(job.progress["index"], 2)

    def test_question_progress_polls_the_run_dir(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        run = "m_run1"
        rd = os.path.join(store.RUNS, run)
        os.makedirs(rd)
        mmlu_ids = [str(q["id"]) for q in store._load_bench_file("questions", "mmlu")]
        with open(os.path.join(rd, "answers.json"), "w") as f:
            json.dump({"mmlu": {mmlu_ids[0]: "A", mmlu_ids[1]: "B"}}, f)
        with open(os.path.join(rd, "pi_stream_mmlu.jsonl"), "w") as f:
            f.write("")
        try:
            manager = jobs.JobManager(poll_interval=0.05)
            job = manager.start("run", run, [sys.executable, "-c",
                                             "import time; time.sleep(0.6)"],
                                dict(os.environ), benches=["mmlu", "gsm8k"])
            manager._track(job, "=== [1/2] bench=mmlu (100 questions) — fresh container")
            job.thread.join(20)
            q = job.questions
            self.assertEqual(q["overall"]["total"], 200)
            self.assertEqual(q["overall"]["answered"], 2)
            self.assertEqual(q["overall"]["percent"], 1.0)
            self.assertEqual(q["current"]["bench"], "mmlu")
            self.assertEqual(q["current"]["answered"], 2)
            self.assertEqual(q["current"]["total"], 100)
            self.assertTrue(any(e["type"] == "questions" for e in job.events))
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_cancel_interrupts_a_silent_job(self):
        manager = jobs.JobManager(poll_interval=0.1)
        step = {"run_name": "quiet", "command": [sys.executable, "-c", "import time; time.sleep(30)"],
                "env": dict(os.environ), "cwd": store.HERE, "benches": None}
        job = manager.start_steps([step], mode="score", kind="raw")
        time.sleep(0.4)
        self.assertTrue(manager.cancel(job.job_id))
        job.thread.join(10)
        self.assertFalse(job.thread.is_alive(), "cancel must not wait for output")
        self.assertEqual(job.status, "cancelled")
        self.assertFalse(manager.cancel(job.job_id), "a finished job cannot be cancelled")

    def test_single_run_auto_scores_on_completion(self):
        manager = jobs.JobManager(poll_interval=0.05)
        step = {"run_name": "no-such-run-auto-score", "model": "m", "note": "",
                "command": [sys.executable, "-c", "print('run done')"],
                "env": dict(os.environ), "cwd": store.HERE, "benches": ["gsm8k"]}
        job = manager.start_steps([step], mode="run", kind="run", auto_score=True)
        job.thread.join(30)
        log = [e.get("message", "") for e in job.events if e["type"] == "log"]
        self.assertTrue(any("score.py" in line for line in log), log)

    def test_step_hook_reports_start_and_done(self):
        tmp = tempfile.mkdtemp()
        saved = store.RUNS, store.RESULTS, store.META
        store.RUNS = os.path.join(tmp, "runs")
        store.RESULTS = os.path.join(tmp, "results")
        store.META = os.path.join(tmp, "meta")
        try:
            manager = jobs.JobManager(poll_interval=0.1)
            calls = []

            def hook(phase, step, **info):
                calls.append((phase, step["run_name"], info.get("returncode")))

            def step(name):
                return {"run_name": name, "model": name, "note": "",
                        "command": [sys.executable, "-c", "print('hi')"],
                        "env": dict(os.environ), "cwd": store.HERE,
                        "benches": ["gsm8k"]}

            job = manager.start_steps([step("a"), step("b")], mode="run", kind="run",
                                      step_hook=hook, auto_score=False)
            job.thread.join(30)
            self.assertEqual(job.status, "completed")
            self.assertEqual(calls, [("start", "a", None), ("done", "a", 0),
                                     ("start", "b", None), ("done", "b", 0)])
            self.assertEqual(job.queue_public()["done"], ["a", "b"])
        finally:
            store.RUNS, store.RESULTS, store.META = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def test_lock_is_exclusive(self):
        tmp = tempfile.mkdtemp()
        saved = os.environ.get("QUALITY_BENCH_LOCK")
        os.environ["QUALITY_BENCH_LOCK"] = os.path.join(tmp, ".quality-bench.lock")
        path = jobs.lock_path()
        try:
            self._lock_test(path)
        finally:
            if saved is None:
                os.environ.pop("QUALITY_BENCH_LOCK", None)
            else:
                os.environ["QUALITY_BENCH_LOCK"] = saved
            shutil.rmtree(tmp, ignore_errors=True)

    def _lock_test(self, path):
        owner = jobs.acquire_lock("run-a", "test")
        self.assertEqual(owner["run_name"], "run-a")
        with self.assertRaises(jobs.JobBusy):
            jobs.acquire_lock("run-b", "test")
        jobs.release_lock(path)
        self.assertFalse(os.path.exists(path))


class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # a real run on the host holds the shared lock: keep the test locks apart
        cls.tmp = tempfile.mkdtemp()
        cls._saved_lock = os.environ.get("QUALITY_BENCH_LOCK")
        os.environ["QUALITY_BENCH_LOCK"] = os.path.join(cls.tmp, ".lock")
        cls._saved_queue = os.environ.get("QUALITY_BENCH_QUEUE")
        os.environ["QUALITY_BENCH_QUEUE"] = os.path.join(cls.tmp, "queue.json")
        cls.app = App(port=0, swap_config=os.path.join(HERE, "nonexistent.yml"))
        cls.server = Server(("127.0.0.1", 0), Handler)
        cls.server.app = cls.app
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        if cls._saved_lock is None:
            os.environ.pop("QUALITY_BENCH_LOCK", None)
        else:
            os.environ["QUALITY_BENCH_LOCK"] = cls._saved_lock
        if cls._saved_queue is None:
            os.environ.pop("QUALITY_BENCH_QUEUE", None)
        else:
            os.environ["QUALITY_BENCH_QUEUE"] = cls._saved_queue
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def get(self, path):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=20) as r:
            return r.status, json.loads(r.read() or b"{}")

    def post(self, path, body):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}", data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json",
                     "X-Quality-Bench-Token": self.app.token})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read() or b"{}")

    def test_health_and_static(self):
        status, data = self.get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(data["status"], "ok")
        self.assertTrue(data.get("assets"))
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/", timeout=20) as r:
            html = r.read().decode()
        self.assertIn(self.app.token, html)
        self.assertIn(f'name="qb-assets" content="{data["assets"]}"', html)

    def test_reads(self):
        _, benches = self.get("/api/benches")
        self.assertEqual(len(benches["benches"]), len(store.BENCH_KEYS))
        _, runs = self.get("/api/runs")
        self.assertIn("runs", runs)
        _, compare = self.get("/api/compare")
        self.assertIn("rows", compare)
        _, report = self.get("/api/report")
        self.assertIn("reports", report)
        _, archive = self.get("/api/archive")
        self.assertIn("runs", archive)

    def test_plan_and_run_start(self):
        _, plan = self.post("/api/plan", {"model": "m", "benches": ["gsm8k"],
                                          "seed": "", "note": "n"})
        self.assertEqual(plan["env"]["BENCH_ORDER"], "gsm8k")
        self.assertEqual(plan["command"][2], "m")
        self.assertEqual(plan["env"]["BENCH_SEED"], "")
        _, job = self.post("/api/runs", {"model": "__no_such_model__"})
        self.assertIn(job["job_id"], self.app.jobs.jobs)
        self.assertEqual(job["questions"]["overall"]["total"],
                         sum(b["questions"] for b in store.benches()))
        _, queue = self.get("/api/queue")
        self.assertTrue(any(i["run_name"] == job["run_name"] and i["state"] == "running"
                            for i in queue["items"]))
        self.app.jobs.jobs[job["job_id"]].thread.join(60)
        _, queue = self.get("/api/queue")
        self.assertTrue(any(i["run_name"] == job["run_name"] and i["state"] == "failed"
                            for i in queue["items"]))
        _, subset = self.post("/api/runs", {"model": "__no_such_model__",
                                            "benches": ["gsm8k", "mmlu"]})
        self.assertEqual(subset["questions"]["overall"]["total"], 200)
        self.app.jobs.jobs[subset["job_id"]].thread.join(60)

    def test_progress_and_active_endpoints(self):
        status, active = self.get("/api/active")
        self.assertEqual(status, 200)
        self.assertIn("run", active)
        self.assertIn("recent", active)
        self.assertIn("job", active)
        self.assertIn("busy", active)
        self.assertIsInstance(active["busy"], bool)
        run_name = store.known_runs()[0]
        if os.path.isdir(os.path.join(store.RUNS, run_name)):
            _, snap = self.get(f"/api/runs/{run_name}/progress")
            self.assertEqual(snap["run_name"], run_name)
            self.assertIn("overall", snap)
            self.assertIn("current", snap)
            self.assertEqual(snap["overall"]["total"],
                             sum(b["questions"] for b in store.benches()))
            _, log = self.get(f"/api/runs/{run_name}/log?limit=50")
            self.assertEqual(log["run_name"], run_name)
            self.assertIn("source", log)
            self.assertIsInstance(log["lines"], list)
            _, curve = self.get(f"/api/runs/{run_name}/curve")
            self.assertEqual(curve["run_name"], run_name)
            self.assertIn("points", curve)
            self.assertIn("benches", curve)
        _, dash = self.get("/api/dashboard")
        self.assertIn("candidates", dash)
        self.assertEqual(dash["runs"], [])
        _, queue = self.get("/api/queue")
        self.assertIn("active", queue)
        self.assertIsInstance(queue["items"], list)
        _, removed = self.post("/api/queue/remove", {"id": "nope"})
        self.assertFalse(removed["removed"])

    def test_bench_questions_and_answers_endpoints(self):
        run_name = next((n for n in store.known_runs()
                         if os.path.isdir(os.path.join(store.RUNS, n))), None)
        self.assertIsNotNone(run_name)
        status, q = self.get(f"/api/runs/{run_name}/questions/mmlu")
        self.assertEqual(status, 200)
        self.assertEqual(q["bench"], "mmlu")
        self.assertEqual(q["total"], 100)
        self.assertIn("rows", q)
        self.assertIn("prompt", q["rows"][0])
        status, a = self.get(f"/api/runs/{run_name}/answers/mmlu")
        self.assertEqual(status, 200)
        self.assertIsInstance(a["content"], str)
        status, he = self.get(f"/api/runs/{run_name}/questions/humaneval")
        self.assertEqual(status, 200)
        self.assertEqual(he["total"], 30)
        self.assertLessEqual(sum(1 for r in he["rows"] if r["answered"]), 30)

    def test_queue_persists_on_the_backend_and_runs_the_batch(self):
        self.post("/api/queue/clear", {})
        _, added = self.post("/api/queue/add", {"run": {
            "model": "__no_such_model__", "run_id": "q1", "benches": ["gsm8k"]}})
        self.assertEqual(added["item"]["state"], "queued")
        self.assertNotIn("request", added["item"])
        self.post("/api/queue/add", {"run": {"model": "__no_such_model__", "run_id": "q2"}})
        self.post("/api/queue/add", {"run": {"model": "__no_such_model__", "run_id": "q1"}})
        _, queue = self.get("/api/queue")
        self.assertEqual([i["state"] for i in queue["items"]], ["queued"] * 3)
        self.assertFalse(queue["active"])
        before = len(self.app.jobs.jobs)
        _, job = self.post("/api/queue/start", {})
        self.assertTrue(job.get("started"))
        self.assertEqual(len(self.app.jobs.jobs), before + 1)
        self.assertEqual(job["queue"]["total"], 3)
        self.assertEqual(job["queue"]["index"], 1)
        self.assertTrue(job["run_name"].endswith("__no_such_model___q1"))
        self.app.jobs.jobs[job["job_id"]].thread.join(90)
        _, queue = self.get("/api/queue")
        self.assertEqual([i["state"] for i in queue["items"]], ["failed"] * 3)
        self.assertTrue(all(i["error"] for i in queue["items"]))
        self.assertFalse(queue["active"])
        first_id = queue["items"][0]["id"]
        _, removed = self.post("/api/queue/remove", {"id": first_id})
        self.assertTrue(removed["removed"])
        self.assertEqual(len(removed["items"]), 2)
        _, cleared = self.post("/api/queue/clear", {})
        self.assertEqual(cleared["items"], [])
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.post("/api/queue/start", {})
        self.assertEqual(ctx.exception.code, 400)

    def test_adding_to_queue_while_run_active_arms_queue(self):
        self.post("/api/queue/clear", {})
        job = self.app.jobs.start("run", "fake_active",
                                  ["python3", "-c", "import time; time.sleep(30)"],
                                  dict(os.environ), store.HERE)
        try:
            time.sleep(0.2)
            self.post("/api/queue/add", {"run": {"model": "__no_such_model__", "run_id": "next1"}})
            _, queue = self.get("/api/queue")
            self.assertTrue(queue["active"])
            self.assertEqual([i["state"] for i in queue["items"]], ["queued"])
        finally:
            self.app.jobs.cancel(job.job_id)
            job.thread.join(10)
            self.post("/api/queue/clear", {})

    def test_queue_reorder_moves_queued_items_and_pending_steps(self):
        self.post("/api/queue/clear", {})
        ids = []
        for name in ("ra", "rb", "rc"):
            _, added = self.post("/api/queue/add", {"run": {
                "model": "__no_such_model__", "run_id": name}})
            ids.append(added["item"]["id"])
        _, moved = self.post("/api/queue/reorder", {"id": ids[2], "direction": "up"})
        self.assertEqual([i["id"] for i in moved["items"]], [ids[0], ids[2], ids[1]])
        _, moved = self.post("/api/queue/reorder", {"id": ids[0], "direction": "down"})
        self.assertEqual([i["id"] for i in moved["items"]], [ids[2], ids[0], ids[1]])
        env = dict(os.environ)
        steps = [{"run_name": f"r{n}", "item_id": ids[n],
                  "command": ["python3", "-c", "import time; time.sleep(30)"],
                  "env": env, "cwd": store.HERE} for n in range(3)]
        job = self.app.jobs.start_steps(steps, mode="run", kind="run")
        try:
            time.sleep(0.2)
            self.assertTrue(self.app.jobs.reorder_steps([ids[0], ids[2], ids[1]]))
            pending = [s["item_id"] for s in job.steps[job.step_index:]]
            self.assertEqual(pending, [ids[2], ids[1]])
        finally:
            self.app.jobs.cancel(job.job_id)
            job.thread.join(10)
            self.post("/api/queue/clear", {})

    def test_queue_cancel_disarms_and_stops_active_job(self):
        self.post("/api/queue/clear", {})
        self.post("/api/queue/add", {"run": {"model": "__no_such_model__", "run_id": "c1"}})
        runqueue.arm(True)
        job = self.app.jobs.start("run", "fake_cancel",
                                  ["python3", "-c", "import time; time.sleep(30)"],
                                  dict(os.environ), store.HERE)
        try:
            _, res = self.post("/api/queue/cancel", {})
            self.assertTrue(res["cancelled"])
            self.assertFalse(res["active"])
            self.assertEqual([i["state"] for i in res["items"]], ["queued"])
            job.thread.join(10)
            self.assertEqual(job.status, "cancelled")
            self.assertFalse(runqueue.state()["active"])
        finally:
            self.post("/api/queue/clear", {})

    def test_queue_worker_starts_an_armed_queue_when_idle(self):
        self.post("/api/queue/clear", {})
        _, added = self.post("/api/queue/add", {"run": {
            "model": "__no_such_model__", "run_id": "w1"}})
        self.post("/api/queue/add", {"run": {"model": "__no_such_model__", "run_id": "w2"}})
        runqueue.arm(True)
        job = self.app.queue_tick()
        self.assertIsNotNone(job)
        self.assertEqual(job.queue_public()["total"], 2)
        job.thread.join(90)
        _, queue = self.get("/api/queue")
        self.assertEqual([i["state"] for i in queue["items"]], ["failed", "failed"])
        self.assertFalse(queue["active"])
        self.assertIsNone(self.app.queue_tick())
        self.post("/api/queue/clear", {})

    def test_queue_reports_existing_run_dirs(self):
        self.post("/api/queue/clear", {})
        known = next(n for n in store.known_runs()
                     if os.path.isdir(os.path.join(store.RUNS, n)))
        done = runqueue.add({"model": "m", "run_id": "r"})
        runqueue.update(done["id"], state="failed", error="interrupted", run_name=known)
        queued = runqueue.add({"model": "other", "run_id": "new"})
        _, queue = self.get("/api/queue")
        by_id = {i["id"]: i for i in queue["items"]}
        self.assertTrue(by_id[done["id"]]["run_exists"])
        self.assertFalse(by_id[queued["id"]]["run_exists"])
        self.assertIn("compactions", by_id[done["id"]])
        self.assertIn("compactions", by_id[queued["id"]])
        self.post("/api/queue/clear", {})

    def test_validation_errors(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.post("/api/runs", {})
        self.assertEqual(ctx.exception.code, 400)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.post("/api/unknown", {})
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
