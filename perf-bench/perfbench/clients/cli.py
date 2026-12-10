"""Command-line client. Keeps the historical flags and output shape."""
from __future__ import annotations

import argparse
import json
import os
import sys

from perfbench import config, options, plan as plan_mod, runner, util
from perfbench.clients import HERE
from perfbench.reporting import ConsoleReporter

USAGE_NOTE = (
    "Nothing to test: no target/model/tests were given and no usable config was found.\n"
    "Point --target/--host/--model at a server and pick tests, or create a config file\n"
    "(see config.example.json). Examples:\n"
    "  bench.py --host 127.0.0.1 --port 8080 --model my-model --tests prefill,decode\n"
    "  bench.py --config ./perf-bench.json --tag nightly\n"
    "  bench.py --llama-bench /path/to/llama-bench --gguf model.gguf\n"
)


def build_parser(prog: str = "bench.py") -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog=prog,
        description="Portable inference performance harness (OpenAI-compatible API).",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=USAGE_NOTE)
    p.add_argument("--config", help="config file (.json, or .yaml when PyYAML is available)")
    for o in options.OPTIONS:
        if o.name == "dry_run":
            p.add_argument(o.flag, dest=o.name, action="store_true", help=o.help)
            continue
        kwargs = {"dest": o.name, "help": o.help}
        if o.enum:
            kwargs["choices"] = list(o.enum)
        if o.type == "int":
            kwargs["type"] = int
        if o.type == "append":
            kwargs["action"] = "append"
        p.add_argument(o.flag, **kwargs)
    p.add_argument("--list-tests", action="store_true", help="list built-in tests and exit")
    p.add_argument("--list-targets", action="store_true", help="list presets and exit")
    return p


def _request_from_args(args) -> dict:
    req = {}
    for o in options.OPTIONS:
        value = getattr(args, o.name, None)
        if value is None:
            continue
        if o.type == "bool" and not value:
            continue
        req[o.name] = value
    return req


def _find_cli_config(argv: list[str]) -> str | None:
    for i, a in enumerate(argv):
        if a == "--config" and i + 1 < len(argv):
            return argv[i + 1]
        if a.startswith("--config="):
            return a.split("=", 1)[1]
    return None


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    parser = build_parser()
    cfg_path = config.find_config(_find_cli_config(argv))
    cfg = config.load_config(cfg_path)
    presets = config.load_presets(cfg, HERE)
    args = parser.parse_args(argv)

    if args.list_targets:
        for key, value in presets.items():
            print(f"{key}: {value.get('host', '?')}:{value.get('port', '?')} "
                  f"model={value.get('model', '-')}")
        return 0
    if args.list_tests:
        for name in options.BUILTIN_TESTS:
            path = os.path.join(HERE, "tests", name + ".json")
            desc = (util.read_structured(path) or {}).get("description", "") \
                if os.path.isfile(path) else ""
            print(f"{name}: {desc}")
        print(f"(suite files accepted from {os.path.join(HERE, 'tests')})")
        return 0

    touched = [a for a in argv if not a.startswith("--list")
               and not a.startswith("--dry")]
    cfg_has_target = any(cfg.get(k) for k in
                         ("targets", "target", "host", "model", "tests"))
    if not touched and (not cfg_path or not cfg_has_target):
        parser.print_help()
        print("\n" + USAGE_NOTE)
        return 2

    req = _request_from_args(args)
    try:
        plan = plan_mod.build(req, cfg, presets, root=HERE, config_path=cfg_path)
    except (plan_mod.PlanError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.dry_run:
        print(json.dumps(plan.legacy_dry_run(), indent=2))
        return 0

    try:
        result = runner.execute(plan, ConsoleReporter(), client="cli")
    except Exception as exc:
        print(f"error: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    print(f"\nSaved {len(result['rows'])} rows -> {plan.out_dir}/runs.csv; "
          f"summarize with: summarize.py")
    return 0
