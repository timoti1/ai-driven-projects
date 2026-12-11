"""Build A/B arm specs from llama-swap configs plus user overrides."""
import json
import os
import re
import shlex

from perfbench import config as config_mod

OVERRIDE_FLAGS = {
    "batch_size": "--batch-size",
    "ubatch_size": "--ubatch-size",
    "ctx_size": "--ctx-size",
    "spec_type": "--spec-type",
    "draft_n_max": "--spec-draft-n-max",
    "draft_p_min": "--spec-draft-p-min",
    "threads": "--threads",
    "parallel": "--parallel",
}

DEFAULT_SSH_USER = "timoti"


def load_swap(cfg: dict) -> dict:
    path = config_mod.llama_swap_dir(cfg)
    if not path:
        return {}
    try:
        import yaml
    except ImportError:
        return {}
    try:
        with open(path, encoding="utf-8") as fh:
            return yaml.safe_load(fh) or {}
    except OSError:
        return {}


def resolve_cmd(cmd: str, macros: dict) -> str:
    out = str(cmd or "")
    for _ in range(5):
        new = re.sub(r"\$\{([A-Za-z0-9_.-]+)\}",
                     lambda m: str(macros.get(m.group(1), m.group(0))), out)
        if new == out:
            break
        out = new
    return out


def _set_flag(tokens: list[str], flag: str, value) -> None:
    text = str(value)
    for i, tok in enumerate(tokens):
        if tok == flag:
            tokens[i + 1:i + 2] = [text]
            return
        if tok.startswith(flag + "="):
            tokens[i] = f"{flag}={text}"
            return
    tokens.extend([flag, text])


def _drop_flag(tokens: list[str], flag: str) -> None:
    out = []
    skip = False
    for tok in tokens:
        if skip:
            skip = False
            continue
        if tok == flag:
            skip = True
            continue
        if tok.startswith(flag + "="):
            continue
        out.append(tok)
    tokens[:] = out


DEFAULT_FLAG_KEYS = {
    "--batch-size": "batch_size",
    "--ubatch-size": "ubatch_size",
    "--ctx-size": "ctx_size",
    "--spec-type": "spec_type",
    "--spec-draft-n-max": "draft_n_max",
    "--spec-draft-p-min": "draft_p_min",
    "--threads": "threads",
}


def model_defaults(cfg: dict, model: str) -> dict:
    """Base tunable flags of a model as configured in llama-swap."""
    swap = load_swap(cfg)
    entry = (swap.get("models") or {}).get(model) or {}
    cmd = resolve_cmd(entry.get("cmd", ""), swap.get("macros") or {})
    tokens = shlex.split(cmd)
    out = {}
    for i, tok in enumerate(tokens):
        key = DEFAULT_FLAG_KEYS.get(tok)
        if key and i + 1 < len(tokens):
            out[key] = tokens[i + 1]
    return out


def build_arm(spec_base: dict, arm_in: dict, ssh: str) -> dict:
    """One arm: llama-swap base flags + overrides, rendered as ssh templates."""
    model = spec_base["model"]
    swap = spec_base["swap"]
    entry = (swap.get("models") or {}).get(model) or {}
    cmd = resolve_cmd(entry.get("cmd", ""), swap.get("macros") or {})
    tokens = shlex.split(cmd)
    if not tokens:
        raise ValueError(f"model '{model}' has no launch command in the llama-swap config")
    binary = tokens[0]
    flags = tokens[1:]
    _drop_flag(flags, "--port")
    _drop_flag(flags, "--host")
    env = " ".join(str(e) for e in (entry.get("env") or []))
    overrides = {k: v for k, v in (arm_in or {}).items()
                 if k not in ("name", "extra") and v not in (None, "")}
    changed = []
    for key, value in overrides.items():
        flag = OVERRIDE_FLAGS.get(key)
        if not flag:
            raise ValueError(f"unknown arm parameter '{key}'")
        _set_flag(flags, flag, value)
        changed.append(f"{flag} {value}")
    extra = str((arm_in or {}).get("extra") or "").strip()
    if extra:
        changed.append(extra)
    flags_str = " ".join(shlex.quote(t) for t in flags)
    name = str((arm_in or {}).get("name") or "").strip() or f"arm{len(changed)}"
    extra_part = (extra + " ") if extra else ""
    launch = (f"{ssh} 'mkdir -p /home/{spec_base['ssh_user']}/bench && nohup "
              f"env {env} {shlex.quote(binary)} {flags_str} --host 0.0.0.0 --port {{port}} "
              f"{extra_part}> /home/{spec_base['ssh_user']}/bench/{{log}}.log "
              f"2>&1 & echo STARTED_PID=$!'")
    return {
        "name": name,
        "args": " ".join(changed),
        "launch": launch,
        "ready": (f"{ssh} \"curl -s -o /dev/null -w '%{{http_code}}' "
                  f"http://127.0.0.1:{{port}}/health\""),
        "version": f"{ssh} 'curl -s http://127.0.0.1:{{port}}/props'",
        "teardown": f"{ssh} 'pkill -f -- \"--port[ ]{{port}}\" || true'",
        "logtail": (f"{ssh} 'tail -c 1500 /home/{spec_base['ssh_user']}/bench/"
                    f"{{log}}.log 2>/dev/null || echo NO_LOG'"),
        "ready_timeout": int(spec_base.get("ready_timeout") or 600),
    }


def build_spec(body: dict, cfg: dict) -> dict:
    """Validate the wizard form and produce a runnable A/B spec dict."""
    model = str(body.get("model") or "").strip()
    host = str(body.get("host") or "").strip()
    if not model or not host:
        raise ValueError("model and host are required")
    swap = load_swap(cfg)
    if model not in (swap.get("models") or {}):
        known = ", ".join(sorted((swap.get("models") or {}))[:8])
        raise ValueError(f"model '{model}' is not in the llama-swap config "
                         f"(known: {known}...)")
    ssh_user = str(body.get("ssh_user") or DEFAULT_SSH_USER).strip()
    ssh = f"ssh -o BatchMode=yes {ssh_user}@{host}"
    port = int(body.get("port") or 5806)
    arms_in = body.get("arms") or []
    if not isinstance(arms_in, list) or len(arms_in) < 2:
        raise ValueError("an A/B spec needs at least two arms")
    base = {"model": model, "swap": swap, "ssh_user": ssh_user,
            "ready_timeout": body.get("ready_timeout")}
    spec = {
        "_comment": ("generated by the web A/B wizard from the llama-swap config; "
                     "arms differ only in the listed overrides"),
        "endpoint": {"scheme": "http", "host": host, "port": port, "model": model},
        "port": port,
        "prompt_tokens": int(body.get("prompt_tokens") or 8000),
        "ready_timeout": int(body.get("ready_timeout") or 600),
        "gpu_sample": f"{ssh} 'rocm-smi --showuse --showmeminfo vram --json'",
        "cmdline": (f"{ssh} 'for p in $(pgrep -f -- \"--port[ ]{{port}}\"); do "
                    f"tr \"\\0\" \" \" < /proc/$p/cmdline; echo; done'"),
        "arms": [build_arm(base, arm, ssh) for arm in arms_in],
    }
    return spec


def save_spec(body: dict, root: str) -> str:
    """Write a generated spec to <root>/ab.<name>.json and return the path."""
    from perfbench import results
    name = re.sub(r"[^A-Za-z0-9._-]", "-", str(body.get("name") or "").strip())
    if not name:
        raise ValueError("spec name is required")
    spec = body.get("spec")
    if not isinstance(spec, dict) or not isinstance(spec.get("arms"), list):
        raise ValueError("spec must be an object with an arms list")
    path = os.path.join(root, f"ab.{name}.json")
    results.write_json_atomic(path, spec)
    return path
