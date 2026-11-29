"""Turn a client request into one validated, client-independent run plan."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any

from perfbench import options, util

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class PlanError(ValueError):
    def __init__(self, message: str, field: str = ""):
        super().__init__(message)
        self.field = field


@dataclass
class Suite:
    name: str
    path: str
    data: dict = field(default_factory=dict)


@dataclass
class Plan:
    targets: list[dict]
    suites: list[Suite]
    params: dict
    tag: str
    out_dir: str
    out_display: str
    gpu: str
    timeout: int
    mode: str
    repeat: int
    prompt_tokens: int
    config: str | None = None
    bench: dict = field(default_factory=dict)

    def public(self) -> dict:
        """Plan representation safe for JSON responses (no secrets)."""
        return {
            "config": self.config,
            "mode": self.mode,
            "targets": [public_target(t) for t in self.targets],
            "suites": [s.name for s in self.suites],
            "suite_paths": [s.path for s in self.suites],
            "tag": self.tag,
            "depths": self.params["depths"],
            "pp_sizes": self.params["pp_sizes"],
            "prompt_tokens": self.params["prompt_tokens"],
            "repeat": self.params["repeat"],
            "timeout": self.timeout,
            "gpu": self.gpu,
            "out": self.out_dir,
            "out_display": self.out_display,
            "llama_bench": self.bench.get("llama_bench", ""),
            "gguf": self.bench.get("gguf", ""),
            "bench_args": self.bench.get("bench_args", ""),
        }

    def legacy_dry_run(self) -> dict:
        """Subset and value conventions printed by the old --dry-run."""
        return {
            "config": self.config,
            "targets": [public_target(t) for t in self.targets],
            "suites": [s.name for s in self.suites],
            "tag": self.tag,
            "depths": self.params["depths"],
            "pp_sizes": self.params["pp_sizes"],
            "repeat": self.params["repeat"],
            "out": self.out_display,
        }


def public_target(t: dict) -> dict:
    out = {k: v for k, v in t.items() if k not in ("api_key",)}
    if out.get("api_key_env"):
        out["api_key_env"] = t["api_key_env"]
    return out


def _cfg_value(cfg: dict, name: str):
    return cfg.get(name) if name in cfg else None


def _pick(req: dict, cfg: dict, name: str):
    if name in req:
        return req[name]
    return _cfg_value(cfg, name)


def _split_targets(items) -> list:
    if not items:
        return []
    if isinstance(items, (str, dict)):
        items = [items]
    return list(items)


def resolve_targets(req: dict, cfg: dict, presets: dict) -> list[dict]:
    items = _split_targets(req.get("targets") or cfg.get("targets") or [])
    out: list[dict] = []
    for it in items:
        if isinstance(it, dict):
            out.append(dict(it))
        elif isinstance(it, str) and it in presets:
            out.append(dict(presets[it]))
        elif isinstance(it, str) and ":" in it:
            host, port = it.rsplit(":", 1)
            try:
                out.append({"host": host, "port": int(port)})
            except ValueError:
                out.append({"host": it})
        elif isinstance(it, str):
            out.append({"host": it})
    if req.get("host"):
        base = {"host": req["host"]}
        for name in ("port", "scheme", "model", "api_key_env", "api_key", "path_prefix"):
            if req.get(name):
                base[name] = req[name]
        out.append(base)
    if not out and isinstance(cfg.get("target"), dict):
        out.append(dict(cfg["target"]))
    elif not out and cfg.get("host"):
        out.append({"host": cfg["host"], **{k: cfg[k] for k in
                    ("port", "scheme", "model", "api_key_env", "api_key", "path_prefix")
                    if cfg.get(k)}})
    defaults = {
        "host": "127.0.0.1",
        "port": 8080,
        "scheme": "http",
        "path_prefix": "",
        "model": req.get("model") or cfg.get("model") or "",
        "api_key_env": "",
        "api_key": "",
    }
    for t in out:
        for key, value in defaults.items():
            t.setdefault(key, value)
        t["port"] = int(t.get("port") or 8080)
        t["base"] = f"{t.get('scheme', 'http')}://{t['host']}:{t['port']}"
    return out


def load_suite(spec: str, root: str = HERE) -> Suite:
    if spec in options.BUILTIN_TESTS:
        path = os.path.join(root, "tests", spec + ".json")
    else:
        path = spec if os.path.isabs(spec) else os.path.join(root, spec)
    if not os.path.isfile(path):
        raise PlanError(f"test suite not found: {spec} (looked at {path})", "tests")
    data = util.read_structured(path)
    if not isinstance(data, dict) or "cases" not in data:
        raise PlanError(f"invalid suite file: {path}", "tests")
    name = os.path.basename(path).rsplit(".", 1)[0]
    return Suite(name=name, path=path, data=data)


def build(req: dict | None, cfg: dict | None = None, presets: dict | None = None,
          root: str = HERE, config_path: str | None = None,
          out_root: str | None = None) -> Plan:
    req = options.normalize_request(req)
    cfg = cfg or {}
    presets = presets or {}
    targets = resolve_targets(req, cfg, presets)
    if not targets:
        raise PlanError(
            "nothing to test: no target/model/tests were given and no target presets "
            "resolved. Point --target/--host at a server or create a config file.",
            "targets",
        )

    tests_value = _pick(req, cfg, "tests")
    if tests_value is None:
        tests_value = ["full"]
    specs = options.parse_list(tests_value)
    if not specs:
        specs = ["full"]
    suites = [load_suite(str(s), root) for s in specs]

    depths = options.parse_int_list(_pick(req, cfg, "depths") or "1024,8192,32768")
    pp_sizes = options.parse_int_list(_pick(req, cfg, "pp_sizes") or "512,2048,8192")
    prompt_tokens = int(_pick(req, cfg, "prompt_tokens") or 8000)
    repeat = int(_pick(req, cfg, "repeat") or 3)
    timeout = int(_pick(req, cfg, "timeout") or 600)
    if repeat < 1 or timeout < 1:
        raise PlanError("repeat and timeout must be positive", "repeat")
    if any(x <= 0 for x in depths + pp_sizes):
        raise PlanError("depths and pp_sizes must be positive", "depths")
    if prompt_tokens < 1:
        raise PlanError("prompt_tokens must be positive", "prompt_tokens")

    out_value = _pick(req, cfg, "out")
    out_display = str(out_value) if out_value else "results"
    base_out = out_root or root
    out_dir = out_value or os.path.join(base_out, "results")
    if not os.path.isabs(out_dir):
        out_dir = os.path.join(base_out, out_dir)
    out_dir = os.path.abspath(out_dir)

    llama_bench = _pick(req, cfg, "llama_bench") or ""
    mode = "llama-bench" if llama_bench else "bench"
    plan = Plan(
        targets=targets, suites=suites,
        params={
            "depths": depths, "pp_sizes": pp_sizes, "prompt_tokens": prompt_tokens,
            "repeat": repeat, "force_depths": "depths" in req,
            "force_pp": "pp_sizes" in req,
        },
        tag=str(_pick(req, cfg, "tag") or ""),
        out_dir=out_dir, out_display=out_display,
        gpu=str(_pick(req, cfg, "gpu") or "auto"),
        timeout=timeout, mode=mode, repeat=repeat, prompt_tokens=prompt_tokens,
        config=config_path,
        bench={"llama_bench": llama_bench, "gguf": _pick(req, cfg, "gguf") or "",
               "bench_args": _pick(req, cfg, "bench_args") or ""},
    )
    if plan.gpu not in ("auto", "off"):
        raise PlanError("gpu must be auto or off", "gpu")
    return plan
