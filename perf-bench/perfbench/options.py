"""Canonical benchmark options and defaults shared by every client."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Option:
    name: str
    flag: str
    type: str
    default: Any
    group: str
    help: str
    enum: tuple = ()
    repeatable: bool = False
    secret: bool = False
    advanced: bool = False


OPTIONS: tuple[Option, ...] = (
    Option("targets", "--target", "append", [], "target",
           "preset name from the presets file, or host:port", repeatable=True),
    Option("host", "--host", "str", None, "target", "server host (default 127.0.0.1)"),
    Option("port", "--port", "int", None, "target", "server port (default 8080)", advanced=True),
    Option("scheme", "--scheme", "str", None, "target", "http or https", enum=("http", "https")),
    Option("path_prefix", "--path-prefix", "str", None, "target",
           "URL path prefix before /v1/..., e.g. /api for OpenRouter", advanced=True),
    Option("model", "--model", "str", None, "target", "model id to test"),
    Option("api_key_env", "--api-key-env", "str", None, "target",
           "name of the env var holding the API key", advanced=True),
    Option("api_key", "--api-key", "str", None, "target",
           "API key literal (less secure)", secret=True, advanced=True),
    Option("tests", "--tests", "list", None, "suites",
           "comma list of suites or a suite file"),
    Option("tag", "--tag", "str", None, "run", "label for this run"),
    Option("depths", "--depths", "list", None, "advanced",
           "context depths for decode, e.g. 1024,8192", advanced=True),
    Option("pp_sizes", "--pp-sizes", "list", None, "advanced",
           "prefill sizes, e.g. 512,2048,8192", advanced=True),
    Option("prompt_tokens", "--prompt-tokens", "int", None, "advanced",
           "prompt size for spec-decode (default 8000)", advanced=True),
    Option("out", "--out", "str", None, "run", "results directory", advanced=True),
    Option("gpu", "--gpu", "str", None, "run", "probe local GPU stats", enum=("auto", "off")),
    Option("repeat", "--repeat", "int", None, "run", "repeat count per measurement"),
    Option("timeout", "--timeout", "int", None, "run", "per-request timeout seconds", advanced=True),
    Option("llama_bench", "--llama-bench", "str", None, "llama-bench",
           "run llama.cpp llama-bench binary instead of API probes", advanced=True),
    Option("gguf", "--gguf", "str", None, "llama-bench", "model file for llama-bench", advanced=True),
    Option("bench_args", "--bench-args", "str", None, "llama-bench",
           "extra arguments passed verbatim to llama-bench", advanced=True),
    Option("dry_run", "--dry-run", "bool", False, "run", "print the resolved plan and exit"),
)

OPTION_BY_NAME = {o.name: o for o in OPTIONS}

DEFAULTS: dict[str, Any] = {
    "targets": [],
    "host": "127.0.0.1",
    "port": 8080,
    "scheme": "http",
    "path_prefix": "",
    "model": "",
    "api_key_env": "",
    "api_key": "",
    "tests": ["full"],
    "tag": "",
    "depths": [1024, 8192, 32768],
    "pp_sizes": [512, 2048, 8192],
    "prompt_tokens": 8000,
    "out": "",
    "gpu": "auto",
    "repeat": 3,
    "timeout": 600,
    "llama_bench": "",
    "gguf": "",
    "bench_args": "",
    "dry_run": False,
}

BUILTIN_TESTS = ("health", "prefill", "decode", "kv-cache", "spec-decode", "full")

GROUPS = (
    ("target", "Target and connection"),
    ("suites", "Suites"),
    ("run", "Run settings"),
    ("advanced", "Advanced"),
    ("llama-bench", "llama-bench"),
)


def schema() -> dict:
    """JSON description of every option for the web and TUI forms."""
    groups = []
    for name, label in GROUPS:
        entries = []
        for o in OPTIONS:
            if o.group != name:
                continue
            entries.append({
                "name": o.name,
                "flag": o.flag,
                "type": o.type,
                "default": DEFAULTS[o.name],
                "help": o.help,
                "required": False,
                "advanced": o.advanced,
                "secret": o.secret,
                "repeatable": o.repeatable,
                "enum": list(o.enum),
            })
        if entries:
            groups.append({"name": name, "label": label, "options": entries})
    return {
        "version": 1,
        "defaults": DEFAULTS,
        "groups": groups,
        "enums": {o.name: list(o.enum) for o in OPTIONS if o.enum},
        "suites": list(BUILTIN_TESTS),
    }


def parse_list(value: Any) -> list:
    """Accept a comma string, a JSON list or a single scalar."""
    if value is None or value == "":
        return []
    if isinstance(value, (list, tuple)):
        return list(value)
    if isinstance(value, str):
        return [x.strip() for x in value.split(",") if x.strip()]
    return [value]


def parse_int_list(value: Any) -> list[int]:
    return [int(x) for x in parse_list(value)]


def normalize_request(body: dict | None) -> dict:
    """Normalize a web/CLI request to canonical types without applying defaults."""
    body = dict(body or {})
    out = {}
    for o in OPTIONS:
        if o.name not in body:
            continue
        v = body[o.name]
        if v is None or v == "":
            continue
        if o.type == "int":
            v = int(v)
        elif o.type == "bool":
            v = bool(v)
        elif o.type == "append":
            v = parse_list(v)
        elif o.name in ("tests", "depths", "pp_sizes"):
            if o.name == "tests":
                v = parse_list(v)
            else:
                v = parse_int_list(v)
        elif o.type == "str":
            v = str(v)
        if o.enum and v not in o.enum:
            raise ValueError(f"{o.name} must be one of {', '.join(o.enum)}")
        out[o.name] = v
    return out
