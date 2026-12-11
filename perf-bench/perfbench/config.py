"""Configuration file discovery and preset loading."""
from __future__ import annotations

import os

from perfbench import util

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def find_config(cli_path: str | None = None) -> str | None:
    cands = []
    if cli_path:
        cands.append(cli_path)
    if os.environ.get("PERF_BENCH_CONFIG"):
        cands.append(os.environ["PERF_BENCH_CONFIG"])
    cands += ["perf-bench.json", "perf-bench.yaml", ".perf-bench.json"]
    xdg = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    appdata = os.environ.get("APPDATA")
    if appdata:
        cands.append(os.path.join(appdata, "perf-bench", "config.json"))
    cands.append(os.path.join(xdg, "perf-bench", "config.json"))
    cands.append(os.path.join(xdg, "perf-bench", "config.yaml"))
    for c in cands:
        if c and os.path.isfile(c):
            return c
    return None


def load_config(path: str | None) -> dict:
    if not path:
        return {}
    return util.read_structured(path) or {}


def load_presets(cfg: dict, root: str = HERE) -> dict:
    candidates = [
        cfg.get("presets", ""),
        os.path.join(root, "presets", "targets.json"),
        os.path.join(root, "presets", "targets.example.json"),
    ]
    path = util.first_existing(*candidates)
    return util.read_structured(path) or {}


def llama_swap_dir(cfg: dict) -> str:
    """llama-swap config.yml path, or '' when unset/missing.

    Accepts a file or a directory containing config.yml.
    """
    for cand in (cfg.get("llama_swap_dir"),
                 os.environ.get("LLAMA_SWAP_CONFIG"),
                 os.environ.get("LLAMA_SWAP_DIR")):
        if not cand:
            continue
        cand = os.path.abspath(os.path.expanduser(str(cand)))
        if os.path.basename(cand).endswith((".yml", ".yaml")):
            if os.path.isfile(cand):
                return cand
        elif os.path.isfile(os.path.join(cand, "config.yml")):
            return os.path.join(cand, "config.yml")
    return ""


def config_root(config_path: str | None, fallback: str = HERE) -> str:
    """Repository/working root used for relative suites and specs."""
    return os.path.dirname(os.path.abspath(config_path)) if config_path else fallback
