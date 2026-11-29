"""Whitelisted configuration profile discovery."""
from __future__ import annotations

import glob
import os


def discover(roots: list[str]) -> list[dict]:
    out = []
    seen = set()
    for root in roots:
        if not root or not os.path.isdir(root):
            continue
        for path in sorted(glob.glob(os.path.join(root, "*.json")) +
                           glob.glob(os.path.join(root, "*.yaml")) +
                           glob.glob(os.path.join(root, "*.yml"))):
            real = os.path.realpath(path)
            if real in seen:
                continue
            seen.add(real)
            name = os.path.relpath(path, root).replace(os.sep, "/")
            out.append({"name": name, "path": real})
    return out


def resolve(name: str, roots: list[str]) -> str | None:
    for item in discover(roots):
        if item["name"] == name or os.path.basename(item["name"]) == name:
            return item["path"]
    return None
