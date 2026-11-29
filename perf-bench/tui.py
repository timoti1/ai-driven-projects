#!/usr/bin/env python3
"""Start the perf-bench terminal UI."""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perfbench import config  # noqa: E402
from perfbench.clients import HERE  # noqa: E402
from perfbench.clients.tui.app import Tui  # noqa: E402


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config")
    p.add_argument("--results-root")
    p.add_argument("--plain", action="store_true")
    args = p.parse_args()
    cfg_path = config.find_config(args.config)
    cfg = config.load_config(cfg_path)
    presets = config.load_presets(cfg, HERE)
    root = args.results_root or os.path.join(HERE, "results")
    app = Tui(cfg, presets, root)
    plain = args.plain or not sys.stdin.isatty() or os.environ.get("TERM") in ("dumb", "")
    if plain:
        app.plain_main()
        return 0
    try:
        import curses  # noqa: F401
    except ImportError:
        app.plain_main()
        return 0
    try:
        app.curses_main()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
