"""Live model discovery for llama-swap, llama.cpp and OpenAI-compatible servers."""
from __future__ import annotations

import json
import os
import urllib.request


def _get(base: str, path: str, key: str, timeout: float):
    req = urllib.request.Request(
        base.rstrip("/") + path,
        headers={"Accept": "application/json",
                 **({"Authorization": "Bearer " + key} if key else {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def list_models(base: str, api_key: str = "", timeout: float = 15,
                path_prefix: str = "") -> dict:
    url = base.rstrip("/") + (path_prefix or "")
    try:
        data = _get(url + "/v1/models", "", api_key, timeout)
    except TypeError:  # older call shape guard
        data = _get(url, "/v1/models", api_key, timeout)
    except Exception as exc:
        return {"models": [], "error": f"{type(exc).__name__}: {exc}", "loaded": None}
    models = []
    for item in data.get("data", []) if isinstance(data, dict) else []:
        if isinstance(item, dict):
            models.append({"id": item.get("id", ""),
                           "owned_by": item.get("owned_by", ""),
                           "created": item.get("created")})
    loaded = None
    try:
        props = _get(url + "/props", "", api_key, timeout)
        if isinstance(props, dict):
            ident = ""
            for k in ("loaded_model_id", "model", "model_alias", "model_path",
                      "display_name"):
                if isinstance(props.get(k), str) and props[k]:
                    ident = props[k]
                    break
            loaded = {"id": ident, "build": props.get("build_info") or "",
                      "ftype": props.get("model_ftype") or ""}
    except Exception:
        pass
    return {"models": models, "error": None, "loaded": loaded}


def resolve_key(api_key_env: str = "", api_key: str = "") -> str:
    if api_key:
        return api_key
    return os.environ.get(api_key_env or "", "")
