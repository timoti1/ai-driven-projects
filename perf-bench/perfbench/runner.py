"""Execute a resolved RunPlan and emit progress through a Reporter."""
from __future__ import annotations

import datetime as dt
import os
import threading
import time

from perfbench import engine, journal as journal_mod, locking, results, util
from perfbench.reporting import Reporter

HEARTBEAT_S = 10


def _now() -> str:
    return dt.datetime.now().astimezone().isoformat(timespec="seconds")


def _heartbeat(reporter: Reporter, rows: list, t0: float, stop: threading.Event) -> None:
    """Periodic 'still working' signal so slow runs are visibly alive."""
    while not stop.wait(HEARTBEAT_S):
        elapsed = int(time.time() - t0)
        reporter.log(f"… working: {len(rows)} row(s) so far, elapsed {elapsed}s")
        reporter.progress(rows=len(rows), elapsed_s=elapsed)


def _case_units(spec: dict, params: dict, repeat: int) -> int:
    """Measurement units one case will produce (for a real progress bar)."""
    t = spec.get("type")
    reps = 1 if t == "spec-decode" else repeat
    if t == "prefill":
        sizes = (params["pp_sizes"] if params.get("force_pp")
                 else (spec.get("tokens") or spec.get("sweep_values")
                       or params["pp_sizes"]))
        return reps * len(sizes if isinstance(sizes, list) else [sizes])
    if t == "decode":
        depths = (params["depths"] if params.get("force_depths")
                  else (spec.get("context_depth") or spec.get("sweep_values")
                        or params["depths"]))
        return reps * len(depths if isinstance(depths, list) else [depths])
    return reps


def _total_units(plan) -> int:
    return sum(_case_units(spec, plan.params, plan.repeat)
               for suite in plan.suites
               for spec in (suite.data.get("cases") or {}).values())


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
    t0 = time.time()
    stop = threading.Event()
    total_units = _total_units(plan)
    reporter.progress(cases_total=total_units, rows=0, elapsed_s=0)
    hb = threading.Thread(target=_heartbeat, args=(reporter, rows, t0, stop),
                          daemon=True, name=f"heartbeat-{run_id}")
    hb.start()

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
                        target.get("path_prefix") or "",
                        target.get("model", ""),
                        target.get("llama_swap_dir") or "")
                    reporter.log(f"target {probe.base} model={target.get('model', '')}")
                    gpu_before = util.gpu_snapshot(plan.gpu)
                    for suite in plan.suites:
                        for name, spec in (suite.data.get("cases") or {}).items():
                            reps = 1 if spec.get("type") == "spec-decode" else plan.repeat
                            for r in range(reps):
                                if cancel_event is not None and cancel_event.is_set():
                                    status = "cancelled"
                                    break
                                case_started = _now()
                                for row in probe.run_case(
                                        name, suite.name, target.get("model", ""),
                                        spec, plan.params, log=reporter.log):
                                    row["target"] = probe.base
                                    row["model"] = target.get("model", "")
                                    row.setdefault("gpu", gpu_before)
                                    row.setdefault("repeat", r + 1)
                                    row.setdefault("started_at", case_started)
                                    row["finished_at"] = _now()
                                    emit(row)
                                    reporter.progress(rows=len(rows),
                                                      cases_done=len(rows),
                                                      cases_total=total_units)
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
    except BaseException as exc:
        # a crashed or interrupted run still belongs in the history
        status = "cancelled" if isinstance(exc, KeyboardInterrupt) else "failed"
        try:
            results.save(rows, plan.out_dir, plan.tag, run_id,
                         meta={"client": client, "plan": plan.public(),
                               "error": f"{type(exc).__name__}: {exc}"},
                         status=status, started_at=started_at, finished_at=_now())
        except Exception:
            pass
        if own_journal:
            jr.close()
            try:
                os.unlink(jr.path)
            except OSError:
                pass
        raise
    finally:
        stop.set()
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
