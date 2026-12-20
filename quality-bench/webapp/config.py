"""Config file and UI settings: CLI flags > config file > defaults."""
import json
import os

NAME = "quality-bench"
HERE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULTS = {
    "host": "192.168.1.104",
    "port": 8080,
    "scheme": "http",
    "path_prefix": "",
    "model": "",
    "api_key_env": "",
    "api_key": "lmstudio",
    "api": "openai-completions",
    "provider": "",
    "ctx": "",
    "seed": 1234,
    "temperature": "",
    "retries": 2,
    "benches": None,          # null = the full default order
    "swap_config": "~/llama-swap/config.yml",
    "ssh_target": "",
    "ssh_pass": "",
    "skip_file_lookup": False,
}


def find_config(path=None):
    candidates = [path, os.environ.get("QUALITY_BENCH_CONFIG"),
                  os.path.join(HERE_DIR, "quality-bench.json")]
    home = os.environ.get("APPDATA") or os.path.join(
        os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), NAME)
    candidates.append(os.path.join(home, "config.json"))
    for cand in candidates:
        if cand and os.path.isfile(cand):
            return os.path.abspath(cand)
    return path if path else None


def load_config(path=None):
    cfg = dict(DEFAULTS)
    path = find_config(path)
    if path:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("config must be a JSON object")
        cfg.update(data)
    return cfg, path


def defaults(host=None):
    """Form defaults: config values, or the endpoint the user passed."""
    cfg, path = load_config()
    out = dict(DEFAULTS)
    out.update({k: v for k, v in cfg.items() if k in DEFAULTS})
    out["path"] = path
    if host:
        out["host"] = host
    return out


def ui_settings_path():
    env = os.environ.get("QUALITY_BENCH_UI_SETTINGS")
    if env:
        return os.path.abspath(env)
    appdata = os.environ.get("APPDATA")
    if appdata:
        return os.path.join(appdata, NAME, "ui-settings.json")
    base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return os.path.join(base, NAME, "ui-settings.json")


def _clean_form(value):
    out = {}
    if not isinstance(value, dict):
        return out
    for key, val in list(value.items())[:60]:
        if not isinstance(key, str) or len(key) > 40 or key in ("api_key", "ssh_pass"):
            continue
        if isinstance(val, bool):
            out[key] = val
        elif isinstance(val, (int, float)):
            out[key] = val
        elif isinstance(val, str) and len(val) <= 300:
            out[key] = val
        elif isinstance(val, list) and len(val) <= 60 and all(
                isinstance(x, str) and len(x) <= 80 for x in val):
            out[key] = val
    return out


def normalize_ui(data):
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
        if isinstance(value.get("columns"), list):
            entry["columns"] = [c for c in value["columns"]
                                if isinstance(c, str) and 0 < len(c) <= 80][:100]
        if isinstance(value.get("columnOrder"), list):
            entry["columnOrder"] = [c for c in value["columnOrder"]
                                    if isinstance(c, str) and 0 < len(c) <= 80][:100]
        if isinstance(value.get("widths"), dict):
            widths = {}
            for key, width in list(value["widths"].items())[:100]:
                try:
                    number = int(width)
                except (TypeError, ValueError):
                    continue
                if isinstance(key, str) and len(key) <= 80:
                    widths[key] = max(40, min(number, 1200))
            entry["widths"] = widths
        if isinstance(value.get("sort"), str) and len(value["sort"]) <= 40:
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
    return {"version": 1, "tables": clean, "run_form": _clean_form(data.get("run_form"))}


def load_ui_settings(path=None):
    path = path or ui_settings_path()
    try:
        with open(path, encoding="utf-8") as f:
            return normalize_ui(json.load(f))
    except (FileNotFoundError, OSError, ValueError, json.JSONDecodeError):
        return normalize_ui({})


def save_ui_settings(data, path=None):
    path = path or ui_settings_path()
    clean = normalize_ui(data)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(clean, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)
    return clean


def write_json_atomic(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)
