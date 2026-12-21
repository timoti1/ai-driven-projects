#!/usr/bin/env python3
"""Parse a llama-swap model entry into the run parameters that decide its behaviour.

Usage (on the llama-swap host): python3 - <model-id> <config.yml>
Prints one JSON object: engine, ctx, kv, draft_kv, spec, draft_tokens, mtp,
reasoning_effort, reasoning_budget, sampling, batch/parallel, flags.
Engine-wrapper models (`cmd ... --config <engine>.json`) resolve through that JSON's exe/args.
"""
import json
import os
import re
import shlex
import sys

ALIASES = {
    "ctx": ["--ctx-size", "-c", "--max-context"],
    "kv_k": ["-ctk", "--cache-type-k"],
    "kv_v": ["-ctv", "--cache-type-v"],
    "draft_kv_k": ["-ctkd", "--spec-draft-cache-type-k"],
    "draft_kv_v": ["-ctvd", "--spec-draft-cache-type-v"],
    "kv": ["--kv"],
    "kv_resident": ["--kv-resident"],
    "spec_type": ["--spec-type"],
    "draft_tokens": ["--spec-draft-n-max", "--draft-max", "--spec"],
    "draft_model": ["--spec-draft-model", "-md", "--model-draft"],
    "draft_ngl": ["--spec-draft-ngl"],
    "mtp_path": ["--mtp"],
    "effort": ["--reasoning-effort", "--reasoning", "-rea"],
    "budget": ["--reasoning-budget"],
    "temp": ["--temp", "--temperature"],
    "top_k": ["--top-k", "--top_k"],
    "top_p": ["--top-p", "--top_p"],
    "min_p": ["--min-p", "--min_p"],
    "repeat_penalty": ["--repeat-penalty"],
    "batch": ["-b", "--batch-size"],
    "ubatch": ["-ub", "--ubatch-size"],
    "flash_attn": ["-fa", "--flash-attn"],
    "parallel": ["--parallel", "-np"],
    "ngl": ["-ngl", "--n-gpu-layers", "--gpu-layers"],
    "threads": ["--threads", "-t"],
    "device": ["--device", "-dev"],
    "expert_cache": ["--expert-cache"],
    "moe_overlap": ["--moe-cache-cpu-overlap"],
    "cache_ram": ["--cache-ram"],
    "cache_reuse": ["--cache-reuse"],
    "prefill": ["--prefill"],
}
BOOL_FLAGS = {
    "--jinja": ("jinja", True),
    "--metrics": ("metrics", True),
    "--no-reasoning-preserve": ("reasoning_preserve", False),
    "--reasoning-preserve": ("reasoning_preserve", True),
    "--no-mmap": ("mmap", False),
    "--mlock": ("mlock", True),
}


def _indent(line):
    return len(line) - len(line.lstrip(" "))


def find_entry(text, key):
    """Block of the model entry: exact key, else name:/aliases: match."""
    pattern = re.compile(rf"^  {re.escape(key)}:\s*$(.*?)(?=^  \S|^\S|\Z)", re.M | re.S)
    m = pattern.search(text)
    if m:
        return m.group(1)
    for m in re.finditer(r"^  (\S[^:]*):\s*$(.*?)(?=^  \S|^\S|\Z)", text, re.M | re.S):
        block = m.group(2)
        if re.search(rf"^\s+name:\s*['\"]?{re.escape(key)}['\"]?\s*$", block, re.M):
            return block
        am = re.search(r"^\s+aliases:\s*\[(.*?)\]", block, re.M)
        if am and key in [x.strip().strip("'\"") for x in am.group(1).split(",")]:
            return block
        al = re.search(r"^\s+aliases:\s*\n((?:\s+-\s+.*\n?)+)", block, re.M)
        if al:
            names = [re.sub(r"^\s+-\s+", "", line).strip().strip("'\"")
                     for line in al.group(1).splitlines() if line.strip()]
            if key in names:
                return block
    return None


def parse_macros(text):
    m = re.search(r"^macros:\s*$(.*?)(?=^\S|\Z)", text, re.M | re.S)
    out = {}
    if m:
        for line in m.group(1).splitlines():
            mm = re.match(r"^  ([A-Za-z0-9_.-]+):\s*(.+?)\s*$", line)
            if mm:
                out[mm.group(1)] = mm.group(2).strip("'\"")
    return out


def entry_cmd(block):
    """`cmd:` value: inline scalar, or a folded/literal block (lines more indented)."""
    lines = block.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^\s*cmd:\s*(.*)$", line)
        if not m:
            continue
        rest = m.group(1).strip()
        base = _indent(line)
        if rest and re.fullmatch(r"[>|][-+]?", rest) is None:
            return rest.strip("'\"")
        parts = []
        for nxt in lines[i + 1:]:
            if not nxt.strip():
                continue
            if _indent(nxt) <= base:
                break
            parts.append(nxt.strip())
        return " ".join(parts)
    return ""


def expand_macros(cmd, macros):
    return re.sub(r"\$\{([A-Za-z0-9_.-]+)\}",
                  lambda m: macros.get(m.group(1), m.group(0)), cmd)


def parse_flags(argv):
    lookup = {}
    for canon, names in ALIASES.items():
        for name in names:
            lookup[name.lower()] = canon
    bools = {k.lower(): v for k, v in BOOL_FLAGS.items()}
    values = {}
    i = 1
    while i < len(argv):
        tok = argv[i]
        name, eq, inline = tok.partition("=")
        lname = name.lower()
        if lname in bools:
            key, val = bools[lname]
            values[key] = val
            i += 1
            continue
        if lname in lookup and eq:
            values[lookup[lname]] = inline
            i += 1
            continue
        if lname in lookup and i + 1 < len(argv):
            values[lookup[lname]] = argv[i + 1]
            i += 2
            continue
        i += 1
    return values


def _num(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        pass
    try:
        return float(value)
    except (TypeError, ValueError):
        return value


def _stem(path):
    base = os.path.basename(str(path))
    base = re.sub(r"\.(gguf|strata|safetensors|json)$", "", base, flags=re.I)
    return re.sub(r"-\d{5}-of-\d{5}$", "", base)


def normalize(key, engine, argv):
    raw = parse_flags(argv)
    out = {"key": key, "engine": engine}
    if "ctx" in raw:
        out["ctx"] = _num(raw["ctx"])
    kv = [raw.get("kv_k"), raw.get("kv_v")]
    if any(kv):
        out["kv"] = "/".join(x or "f16" for x in kv)
    elif raw.get("kv"):
        out["kv"] = raw["kv"]
    dkv = [raw.get("draft_kv_k"), raw.get("draft_kv_v")]
    if any(dkv):
        out["draft_kv"] = "/".join(x or "f16" for x in dkv)
    spec_type = raw.get("spec_type")
    mtp = bool(raw.get("mtp_path")) or str(spec_type or "").lower() == "draft-mtp"
    if spec_type:
        out["spec"] = spec_type
    elif mtp:
        out["spec"] = "mtp"
    if mtp:
        out["mtp"] = True
    if "draft_tokens" in raw:
        out["draft_tokens"] = _num(raw["draft_tokens"])
    if raw.get("draft_model"):
        out["draft_model"] = _stem(raw["draft_model"])
    if raw.get("effort") is not None:
        out["reasoning_effort"] = str(raw["effort"])
    if "budget" in raw:
        out["reasoning_budget"] = _num(raw["budget"])
    if "reasoning_preserve" in raw:
        out["reasoning_preserve"] = raw["reasoning_preserve"]
    for field in ("temp", "top_k", "top_p", "min_p", "repeat_penalty",
                  "batch", "ubatch", "parallel", "ngl", "threads", "draft_ngl",
                  "kv_resident", "cache_ram", "cache_reuse"):
        if field in raw:
            out[field] = _num(raw[field])
    for field in ("flash_attn", "device", "expert_cache", "moe_overlap", "prefill"):
        if field in raw:
            out[field] = raw[field]
    if raw.get("jinja"):
        out["jinja"] = True
    return {k: v for k, v in out.items() if v is not None and v != ""}


def extract(key, text):
    block = find_entry(text, key)
    if block is None:
        raise SystemExit(f"model '{key}' not found in llama-swap config")
    macros = parse_macros(text)
    argv = shlex.split(expand_macros(entry_cmd(block), macros))
    engine = os.path.basename(argv[0]) if argv else ""
    if "--config" in argv:
        idx = argv.index("--config")
        if idx + 1 < len(argv):
            path = os.path.expanduser(argv[idx + 1])
            try:
                with open(path, encoding="utf-8") as f:
                    spec = json.load(f)
            except (OSError, ValueError):
                spec = None
            if isinstance(spec, dict) and spec.get("args"):
                if spec.get("exe"):
                    engine = os.path.basename(spec["exe"])
                argv = [engine] + [str(a) for a in spec["args"]]
    return normalize(key, engine, argv)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("usage: _model_params.py <model-id> <config.yml>")
    with open(os.path.expanduser(sys.argv[2]), encoding="utf-8") as fh:
        print(json.dumps(extract(sys.argv[1], fh.read()), ensure_ascii=False))
