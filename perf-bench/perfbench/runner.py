"""Execute a resolved RunPlan and emit progress through a Reporter."""
from __future__ import annotations

import datetime as dt
import os

from perfbench import engine, journal as journal_mod, locking, results, util
from perfbench.reporting import Reporter


def _now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def execute(plan, reporter: Reporter | None = None, cancel_event=None,
            client: str = "cli", run_id: str | None = None,
            journal: journal_mod.Journal | None = None,
            reconcile_journal: bool = True) -> dict:
    reporter = reporter or Reporter()
    run_id = run_id or results.new_run_id(plan.out_dir)
    started_at = _now()
    owner = locking.benchmark_owner(client, run_id)
    rows: list[dict] = []
    own_journal = journal is None
    jr = journal or journal_mod.Journal(plan.out_dir, run_id)
    status = "completed"

    def emit(row: dict) -> None:
        row.setdefault("tag", plan.tag)
        row.setdefault("run_id", run_id)
        rows.append(row)
        jr.append(row)
        reporter.row(row)

    try:
        with locking.benchmark_lock(plan.out_dir, owner):
            if plan.mode == "llama-bench":
                reporter.log(f"llama-bench {plan.bench.get('llama_bench')}")
                for row in engine.run_llama_bench(
                        plan.bench["llama_bench"], plan.bench.get("gguf", ""),
                        plan.bench.get("bench_args", ""), plan.tag, plan.timeout):
                    row["target"] = "llama-bench"
                    row["model"] = plan.bench.get("gguf", "")
                    emit(row)
            else:
                for target in plan.targets:
                    key = target.get("api_key") or (
                        os.environ.get(target.get("api_key_env") or "", "")
                        if target.get("api_key_env") else "")
                    probe = engine.Probe(
                        target["base"], key, plan.timeout,
                        target.get("path_prefix") or "")
                    reporter.log(f"target {probe.base} model={target.get('model', '')}")
                    gpu_before = util.gpu_snapshot(plan.gpu)
                    for suite in plan.suites:
                        for name, spec in (suite.data.get("cases") or {}).items():
                            reps = 1 if spec.get("type") == "spec-decode" else plan.repeat
                            for r in range(reps):
                                if cancel_event is not None and cancel_event.is_set():
                                    status = "cancelled"
                                    break
                                for row in probe.run_case(
                                        name, suite.name, target.get("model", ""),
                                        spec, plan.params):
                                    row["target"] = probe.base
                                    row["model"] = target.get("model", "")
                                    row.setdefault("gpu", gpu_before)
                                    row.setdefault("repeat", r + 1)
                                    emit(row)
                                    reporter.progress(rows=len(rows), cases_done=len(rows))
                                if cancel_event is not None and cancel_event.is_set():
                                    status = "cancelled"
                                    break
                            if cancel_event is not None and cancel_event.is_set():
                                break
                        if cancel_event is not None and cancel_event.is_set():
                            break
                    util.merge_gpu(rows, util.gpu_snapshot(plan.gpu), gpu_before)
                    if cancel_event is not None and cancel_event.is_set():
                        break
    except BaseException:
        jr.close()
        raise
    finally:
        if own_journal:
            jr.close()

    jpath, cpath = results.save(
        rows, plan.out_dir, plan.tag, run_id,
        meta={"client": client, "plan": plan.public()},
        status=status, started_at=started_at, finished_at=_now())
    if reconcile_journal:
        try:
            os.unlink(jr.path)
        except OSError:
            pass
    reporter.status(status, run_id=run_id, rows=len(rows), json=jpath, csv=cpath)
    return {"run_id": run_id, "rows": rows, "status": status,
            "json": jpath, "csv": cpath, "journal": jr.path}
