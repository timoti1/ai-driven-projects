"""Persistent per-user UI preferences (column visibility and widths)."""
from __future__ import annotations

import json
import os

from perfbench import results

DEFAULTS = {"version": 1, "tables": {}, "run_form": {}, "load_form": {}, "ab_form": {}}


def default_path() -> str:
    env = os.environ.get("PERF_BENCH_UI_SETTINGS")
    if env:
        return os.path.abspath(env)
    appdata = os.environ.get("APPDATA")
    if appdata:
        return os.path.join(appdata, "perf-bench", "ui-settings.json")
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, "perf-bench", "ui-settings.json")


def _clean_columns(value) -> list[str]:
    if not isinstance(value, list):
        return []
    out = []
    for item in value[:100]:
        if isinstance(item, str) and 0 < len(item) <= 80:
            out.append(item)
    return out


def _clean_widths(value) -> dict[str, int]:
    if not isinstance(value, dict):
        return {}
    out = {}
    for key, width in list(value.items())[:100]:
        if not isinstance(key, str) or len(key) > 80:
            continue
        try:
            number = int(width)
        except (TypeError, ValueError):
            continue
        out[key] = max(40, min(number, 1200))
    return out


def _clean_form(value) -> dict:
    """Last form values; secrets are never stored."""
    if not isinstance(value, dict):
        return {}
    out = {}
    for key, val in list(value.items())[:60]:
        if not isinstance(key, str) or len(key) > 40 or key in ("api_key",):
            continue
        if isinstance(val, bool):
            continue
        if isinstance(val, (int, float)):
            out[key] = val
        elif isinstance(val, str) and len(val) <= 300:
            out[key] = val
        elif isinstance(val, list) and len(val) <= 60 and all(
                isinstance(x, str) and len(x) <= 80 for x in val):
            out[key] = val
    return out


def normalize(data) -> dict:
    if not isinstance(data, dict):
        raise ValueError("ui settings must be a JSON object")
    tables = data.get("tables", {})
    if not isinstance(tables, dict):
        raise ValueError("tables must be an object")
    clean = {}
    for name, value in list(tables.items())[:50]:
        if not isinstance(name, str) or len(name) > 80 or not isinstance(value, dict):
            continue
        entry = {}
        if "columns" in value:
            entry["columns"] = _clean_columns(value["columns"])
        if "columnOrder" in value:
            entry["columnOrder"] = _clean_columns(value["columnOrder"])
        if "widths" in value:
            entry["widths"] = _clean_widths(value["widths"])
        if isinstance(value.get("sort"), str) and 0 < len(value["sort"]) <= 40:
            entry["sort"] = value["sort"]
        if value.get("order") in ("asc", "desc"):
            entry["order"] = value["order"]
        try:
            page_size = int(value.get("pageSize"))
            if 5 <= page_size <= 500:
                entry["pageSize"] = page_size
        except (TypeError, ValueError):
            pass
        clean[name] = entry
    return {"version": 1, "tables": clean,
            "run_form": _clean_form(data.get("run_form")),
            "load_form": _clean_form(data.get("load_form")),
            "ab_form": _clean_form(data.get("ab_form"))}


def load(path: str | None = None) -> dict:
    path = path or default_path()
    try:
        with open(path, encoding="utf-8") as f:
            return normalize(json.load(f))
    except (FileNotFoundError, OSError, ValueError, json.JSONDecodeError):
        return {"version": 1, "tables": {}, "run_form": {}, "load_form": {}, "ab_form": {}}


def save(data, path: str | None = None) -> dict:
    path = path or default_path()
    clean = normalize(data)
    path = os.path.abspath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    results.write_json_atomic(path, clean)
    return clean
