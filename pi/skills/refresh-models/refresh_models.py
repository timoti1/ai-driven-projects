#!/usr/bin/env python3
"""Sync llama-swap model list, per-session contexts and vision flags into pi/qwen/opencode configs.

Run per root: python3 refresh_models.py --root <home> --swap <local path to config.yml> [--default MODEL] [--fetch-ssh user@host]
"""
import argparse, json, os, re, shutil, subprocess, sys

# 2026-12-05: was qwen3.8-27b-IQ3XXS-Uncensored (llama-swap entry deleted);
# now the renamed qwen4 entry (assistant model).
DEFAULT_MODEL = "qwen4-35b-a3b-ud"

# llama.cpp accepts the context size as --ctx-size N, --context N or the short -c N
# (Avalon profiles use "-c 200000"); --parallel N splits that total across sessions.
CTX_RE = re.compile(r"(?:^|\s)(?:--ctx-size|--context|-c)(?:\s+|=)(\d+)")
PAR_RE = re.compile(r"(?:^|\s)--parallel(?:\s+|=)(\d+)")
# Strata launch configs reference their profile JSON as: --config /path/to/profile.json
STRATA_JSON_RE = re.compile(r"--config\s+(\S+\.json)")
# Inside the profile JSON the value follows its flag, list form ["--max-context", 200000]
# or dict form {"--max-context": 200000}; allow quoted or bare numbers.
MAXCTX_RES = (
    re.compile(r'"--max-context"\s*[:,]\s*"?(\d+)"?'),
    re.compile(r'"--context"\s*[:,]\s*"?(\d+)"?'),
    re.compile(r'"-c"\s*[:,]\s*"?(\d+)"?'),
)
# Image input is enabled by loading a vision projector: --mmproj <file> or --mmproj=<file>.
# --no-mmproj turns it off explicitly; no flag at all means text-only.
MMPROJ_RE = re.compile(r"(?:^|\s)--mmproj(?:\s+|=)(\S+)")
NOMMPROJ_RE = re.compile(r"(?:^|\s)--no-mmproj(?:\s|=$)")

def read_file_anywhere(path, fetch_ssh):
    """Read path locally if it exists, else via `ssh fetch_ssh cat path` (BatchMode key auth)."""
    try:
        if os.path.exists(path):
            return open(path).read()
    except OSError:
        pass
    if fetch_ssh:
        try:
            r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", fetch_ssh,
                                f"cat '{path}'"], capture_output=True, text=True, timeout=20)
            if r.returncode == 0 and r.stdout.strip():
                return r.stdout
        except Exception:
            pass
    return None

def strata_max_context(path, fetch_ssh, model):
    """Extract the effective --max-context from a strata profile JSON. None if unreadable."""
    txt = read_file_anywhere(path, fetch_ssh)
    if not txt:
        print(f"WARN: {model}: strata config {path} not readable; falling back to capabilities.context",
              file=sys.stderr)
        return None
    for rx in MAXCTX_RES:
        if (m := rx.search(txt)):
            return int(m.group(1))
    print(f"WARN: {model}: no --max-context found in {path}; falling back to capabilities.context",
          file=sys.stderr)
    return None

def strata_has_vision(path, fetch_ssh, model):
    """True если strata JSON профиль содержит блок vision с mmproj.

    PolyStrata/Strata хранит мультимодальность не флагом --mmproj в cmd,
    а блоком "vision" { mmproj, model, ... } внутри профиля JSON.
    """
    txt = read_file_anywhere(path, fetch_ssh)
    if not txt:
        print(f"WARN: {model}: strata config {path} not readable; assuming text-only",
              file=sys.stderr)
        return False
    try:
        d = json.loads(txt)
        vis = d.get("vision")
        if isinstance(vis, dict) and vis.get("mmproj"):
            return True
    except (json.JSONDecodeError, ValueError):
        pass
    # Fallback: грубый поиск по тексту, если JSON не распарсился.
    if re.search(r'"vision"\s*:', txt) and re.search(r'"mmproj"\s*:', txt):
        return True
    print(f"WARN: {model}: no vision block in strata config {path}; assuming text-only",
          file=sys.stderr)
    return False


def parse_swap(text, fetch_ssh=None):
    """model id -> {ctx: per-session context, name: display name, vision: image input}."""
    models, cur = {}, None
    for line in text.splitlines():
        # Commented-out entries stay in the file; they must not leak into the previous model.
        if line.lstrip().startswith("#"):
            continue
        m = re.match(r"^  ([A-Za-z0-9._-]+):\s*$", line)
        if m:
            cur = m.group(1)
            continue
        if not cur:
            continue
        if MMPROJ_RE.search(line):
            models.setdefault(cur, {})["vision"] = True
        elif NOMMPROJ_RE.search(line):
            models.setdefault(cur, {})["vision"] = False
        if m := CTX_RE.search(line):
            models.setdefault(cur, {})["ctx"] = int(m.group(1))
        if m := PAR_RE.search(line):
            models.setdefault(cur, {})["par"] = int(m.group(1))
        if m := re.match(r"^\s+context:\s*(\d+)\s*$", line):
            models.setdefault(cur, {}).setdefault("cap", int(m.group(1)))
        if m := STRATA_JSON_RE.search(line):
            models.setdefault(cur, {}).setdefault("strata_json", m.group(1))
        if m := re.match(r"^    name:\s*(.+)$", line):
            models.setdefault(cur, {})["name"] = m.group(1).strip()
    out = {}
    for n, v in models.items():
        name = v.get("name", n)
        # Primary: capabilities.context (authoritative per-session value, what the server reports)
        vis = bool(v.get("vision"))
        # Vision may also come from a PolyStrata/Strata profile JSON block "vision.mmproj",
        # since strata launch cmd does not carry --mmproj.
        if not vis and "strata_json" in v:
            if strata_has_vision(v["strata_json"], fetch_ssh, n):
                vis = True
        if "cap" in v:
            out[n] = {"ctx": v["cap"], "name": name, "vision": vis}
            continue
        # Fallback for Strata: profile JSON --max-context (per-session, no division)
        if "strata_json" in v:
            eff = strata_max_context(v["strata_json"], fetch_ssh, n)
            if eff is not None:
                out[n] = {"ctx": eff, "name": name, "vision": vis}
                continue
        # Fallback for llama.cpp: ctx // parallel from cmd flags
        if "ctx" in v:
            out[n] = {"ctx": v["ctx"] // v.get("par", 1), "name": name, "vision": vis}
    return out

def backup(p):
    if os.path.exists(p):
        shutil.copyfile(p, p + ".bak-refresh")

def sync_pi_models(p, target, default):
    backup(p)
    d = json.load(open(p))
    ms = [m for m in d["providers"]["llama-cpp"]["models"] if m["id"] in target]
    for m in ms:
        m["contextWindow"] = target[m["id"]]["ctx"]
        m["input"] = inputs(target[m["id"]]["vision"])
    have = {m["id"] for m in ms}
    for mid, t in target.items():
        if mid not in have:
            ms.append({
                "id": mid, "name": t["name"], "reasoning": True,
                "contextWindow": t["ctx"], "maxTokens": 65536, "input": inputs(t["vision"]),
                "cost": {"input": 0, "output": 0, "cacheRead": 0, "cacheWrite": 0},
                "thinkingLevelMap": {"low": "low", "medium": "medium", "high": "high"},
            })
    d["providers"]["llama-cpp"]["models"] = ms
    json.dump(d, open(p, "w"), indent=2)

def inputs(vision):
    return ["text", "image"] if vision else ["text"]


def sync_pi_settings(p, target, default):
    backup(p)
    d = json.load(open(p))
    d["defaultModel"] = default
    # Prune per-model overrides for models llama-swap no longer serves,
    # so stale ids never linger in the pi config.
    pre = "llama-cpp/"
    mtl = d.setdefault("modelThinkingLevels", {})
    for k in [k for k in mtl if k.startswith(pre) and k[len(pre):] not in target]:
        del mtl[k]
    overrides = (d.get("compaction") or {}).get("modelOverrides")
    if isinstance(overrides, dict):
        for k in [k for k in overrides if k.startswith(pre) and k[len(pre):] not in target]:
            del overrides[k]
    mtl[f"llama-cpp/{default}"] = "low"
    json.dump(d, open(p, "w"), indent=2)

def sync_qwen(p, target, default):
    backup(p)
    d = json.load(open(p))
    ms = d["modelProviders"]["llama-cpp"]
    tpl = next(m for m in ms if m.get("id") in target)
    new = []
    for m in ms:
        if m.get("id") not in target:
            continue
        m["generationConfig"]["contextWindowSize"] = target[m["id"]]["ctx"]
        m["isVision"] = target[m["id"]]["vision"]
        new.append(m)
    have = {m.get("id") for m in new}
    for mid, t in target.items():
        if mid not in have:
            e = json.loads(json.dumps(tpl))
            e["id"] = mid
            e["name"] = t["name"]
            e["generationConfig"]["contextWindowSize"] = t["ctx"]
            e["isVision"] = t["vision"]
            new.append(e)
    d["modelProviders"]["llama-cpp"] = new
    d.setdefault("model", {})["name"] = default
    json.dump(d, open(p, "w"), indent=2)

def sync_opencode(p, target, default):
    backup(p)
    d = json.load(open(p))
    ms = d["provider"]["llama-cpp"]["models"]
    new = {}
    for mid, mv in ms.items():
        if mid not in target:
            continue
        mv["limit"]["context"] = target[mid]["ctx"]
        if target[mid]["vision"]:
            mv["modalities"] = {"input": ["text", "image"], "output": ["text"]}
        else:
            mv.pop("modalities", None)
        new[mid] = mv
    for mid, t in target.items():
        if mid not in new:
            new[mid] = {
                "name": t["name"],
                "limit": {"context": t["ctx"], "output": 65536},
                "options": {"reasoningEffort": "low"},
            }
            if t["vision"]:
                new[mid]["modalities"] = {"input": ["text", "image"], "output": ["text"]}
    d["provider"]["llama-cpp"]["models"] = new
    d["model"] = f"llama-cpp/{default}"
    json.dump(d, open(p, "w"), indent=2)

def check(p, kind, target, default):
    d = json.load(open(p))
    errs = []
    want = {k: (v["ctx"], v["vision"]) for k, v in target.items()}
    if kind == "pi-models":
        ms = {m["id"]: (m["contextWindow"], "image" in (m.get("input") or []))
              for m in d["providers"]["llama-cpp"]["models"]}
        for k, v in want.items():
            if ms.get(k) != v:
                errs.append(f"{k}={ms.get(k)}!={v}")
        extra = set(ms) - set(want)
        if extra:
            errs.append(f"extra:{sorted(extra)}")
    elif kind == "pi-settings":
        if d.get("defaultModel") != default:
            errs.append(f"default={d.get('defaultModel')}")
        pre = "llama-cpp/"
        for section in ("modelThinkingLevels",):
            for k in d.get(section, {}):
                if k.startswith(pre) and k[len(pre):] not in target:
                    errs.append(f"stale {section}: {k}")
        overrides = (d.get("compaction") or {}).get("modelOverrides") or {}
        for k in overrides:
            if k.startswith(pre) and k[len(pre):] not in target:
                errs.append(f"stale compaction.modelOverrides: {k}")
    elif kind == "qwen":
        ms = {m["id"]: (m["generationConfig"]["contextWindowSize"], bool(m.get("isVision")))
              for m in d["modelProviders"]["llama-cpp"]}
        for k, v in want.items():
            if ms.get(k) != v:
                errs.append(f"{k}={ms.get(k)}!={v}")
        if d.get("model", {}).get("name") != default:
            errs.append(f"model={d.get('model')}")
    elif kind == "opencode":
        ms = {k: (v["limit"]["context"], "image" in ((v.get("modalities") or {}).get("input") or []))
              for k, v in d["provider"]["llama-cpp"]["models"].items()}
        for k, v in want.items():
            if ms.get(k) != v:
                errs.append(f"{k}={ms.get(k)}!={v}")
        if d.get("model") != f"llama-cpp/{default}":
            errs.append(f"model={d.get('model')}")
    print(("OK  " if not errs else "FAIL") + f" {kind:12} {p}" + (f"  {'; '.join(errs)}" if errs else ""))
    return not errs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True, help="home dir of the target machine (paths are relative to it)")
    ap.add_argument("--swap", required=True, help="local path to llama-swap config.yml")
    ap.add_argument("--default", default=DEFAULT_MODEL, help="default model id to set everywhere")
    ap.add_argument("--fetch-ssh", default=None, help="user@host to ssh-cat strata profile JSONs not readable locally")
    a = ap.parse_args()
    target = parse_swap(open(a.swap).read(), fetch_ssh=a.fetch_ssh)
    if not target:
        sys.exit("no models parsed from swap config")
    default = a.default
    if default not in target:
        sys.exit(f"default model {default} not in swap config")
    jobs = [
        ("pi-models", f"{a.root}/.pi/agent/models.json", lambda p: sync_pi_models(p, target, default)),
        ("pi-settings", f"{a.root}/.pi/agent/settings.json", lambda p: sync_pi_settings(p, target, default)),
        ("qwen", f"{a.root}/.qwen/settings.json", lambda p: sync_qwen(p, target, default)),
        ("opencode", f"{a.root}/.config/opencode/opencode.json", lambda p: sync_opencode(p, target, default)),
    ]
    ok = True
    for kind, p, fn in jobs:
        try:
            fn(p)
            ok &= check(p, kind, target, default)
        except Exception as e:
            print(f"FAIL {kind:12} {p}  {e}")
            ok = False
    print(f"\n{len(target)} models, default={default}")
    for k in sorted(target, key=lambda x: target[x]["ctx"], reverse=True):
        print(f"  {k:32} {target[k]['ctx']:>7}  {'vision' if target[k]['vision'] else 'text'}")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
