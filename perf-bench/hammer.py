#!/usr/bin/env python3
"""hammer.py - saturate an OpenAI-compatible endpoint to create real background load.

Same engine as the web Load generator page: streamed requests with per-request
metrics (ttft, decode tok/s, prefill tok/s, draft acceptance) and GPU snapshots.
Reads and writes the same perf-bench config files and results folder as the web UI.

  python hammer.py --config perf-bench.json --model some-model
  python hammer.py --host 127.0.0.1 --port 8080 --model M --duration 300 --concurrency 2
  python hammer.py --save-config my-load.json --host H --port P --model M
"""
import argparse
import json
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from perfbench import config, loadgen, results  # noqa: E402
from perfbench.clients import HERE  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", help="perf-bench config (.json/.yaml) for target defaults")
    p.add_argument("--save-config", help="write the effective load settings to this JSON file")
    p.add_argument("--host")
    p.add_argument("--port", type=int)
    p.add_argument("--model")
    p.add_argument("--path-prefix", dest="path_prefix")
    p.add_argument("--prompt")
    p.add_argument("--max-tokens", dest="max_tokens", type=int)
    p.add_argument("--concurrency", type=int)
    p.add_argument("--duration", type=int, help="seconds to keep hammering")
    p.add_argument("--timeout", type=int)
    p.add_argument("--temperature", type=float)
    p.add_argument("--tag", default="load")
    p.add_argument("--out", help="results directory (default: repo results/, same as web)")
    p.add_argument("--no-save", action="store_true", help="do not write results to the folder")
    a = p.parse_args()

    cfg_path = config.find_config(a.config)
    cfg = config.load_config(cfg_path)
    presets = config.load_presets(cfg, HERE)
    cli = {k: v for k, v in vars(a).items()
           if k in loadgen.DEFAULTS and k not in ("host", "model", "path_prefix")}
    cli["host"], cli["model"], cli["path_prefix"] = a.host, a.model, a.path_prefix
    params = loadgen.merge(loadgen.resolve_target(cli, cfg, presets))

    if a.save_config:
        out = {"target": {k: params[k] for k in
                          ("host", "port", "model", "path_prefix") if params.get(k)},
               "load": {k: params[k] for k in
                        ("prompt", "max_tokens", "concurrency", "duration",
                         "timeout", "temperature")}}
        results.write_json_atomic(a.save_config, out)
        print(f"saved load config: {a.save_config}")

    if not params["model"]:
        print("error: no model; pass --model or a config/preset with a real model id",
              file=sys.stderr)
        return 2

    cancel = threading.Event()
    print(f"hammering {params['host']}:{params['port']} model={params['model']} "
          f"concurrency={params['concurrency']} duration={params['duration']}s",
          flush=True)
    result = loadgen.run_load(params, emit_log=lambda m: print(m, flush=True),
                              cancel_event=cancel)
    print(f"done: ok={result['ok']} errors={result['errors']}", flush=True)

    if not a.no_save and result["rows"]:
        out_dir = os.path.abspath(a.out or cfg.get("out") or os.path.join(HERE, "results"))
        run_id = results.new_run_id(out_dir)
        started = min((r["done"] for r in result["rows"]), default=None)
        finished = max((r["done"] for r in result["rows"]), default=None)
        results.save(result["rows"], out_dir, a.tag, run_id,
                     meta={"client": "cli", "mode": "load",
                           "target": params["host"], "model": params["model"]},
                     started_at=started, finished_at=finished)
        print(f"results: {os.path.join(out_dir, f'run-{run_id}.json')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
