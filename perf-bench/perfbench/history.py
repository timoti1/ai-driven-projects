"""Read-only, recursive, multi-root run history."""
from __future__ import annotations

import datetime as dt
import glob
import json
import os
import re
import statistics

from perfbench import results, summary

SPREAD_RE = re.compile(r"spread=([\d.]+)%")


def _iso(ts: float | None = None) -> str:
    return dt.datetime.fromtimestamp(ts or 0).astimezone().isoformat(timespec="seconds")


class History:
    def __init__(self, roots: list[str]):
        self.roots = [os.path.abspath(r) for r in roots]

    def root_names(self) -> dict[str, str]:
        names: dict[str, str] = {}
        used: set[str] = set()
        for root in self.roots:
            base = os.path.basename(root.rstrip(os.sep)) or root
            name = base
            n = 2
            while name in used:
                name = f"{base}-{n}"
                n += 1
            used.add(name)
            names[name] = root
        return names

    def scan(self) -> tuple[list[dict], list[dict]]:
        entries: list[dict] = []
        warnings: list[dict] = []
        names = self.root_names()
        for name, root in names.items():
            if not os.path.isdir(root):
                warnings.append({"path": root, "reason": "history root missing"})
                continue
            for dirpath, dirnames, filenames in os.walk(root):
                dirnames[:] = [d for d in dirnames
                               if not d.startswith(".") and d != "__pycache__"]
                rel = os.path.relpath(dirpath, root)
                root_name = name if rel == "." else f"{name}/{rel}".replace(os.sep, "/")
                for fn in sorted(filenames):
                    if not (fn.startswith("run-") and fn.endswith(".json")):
                        continue
                    path = os.path.join(dirpath, fn)
                    try:
                        with open(path, encoding="utf-8") as f:
                            doc = json.load(f)
                        entry = self._entry(root_name, path, doc, fn)
                        if entry:
                            entries.append(entry)
                    except Exception as exc:
                        warnings.append({"path": path,
                                         "reason": f"{type(exc).__name__}: {exc}"})
        entries.sort(key=lambda e: (e.get("ts") or "", e.get("run_id") or ""),
                     reverse=True)
        return entries, warnings

    def _entry(self, root_name: str, path: str, doc: dict, fn: str) -> dict | None:
        rows = doc.get("rows")
        if not isinstance(rows, list):
            return None
        run_id = str(doc.get("run_id") or fn[len("run-"):-len(".json")])
        first = next((r for r in rows if isinstance(r, dict)), {})
        tests = []
        for r in rows:
            t = str(r.get("test", "")).split("/")[0]
            if t and t not in tests:
                tests.append(t)
        raw_status = doc.get("status")
        if raw_status:
            status = raw_status
        elif doc.get("schema_version") is None:
            status = "legacy"
        else:
            status = "completed"
        spread = 0.0
        for r in rows:
            m = SPREAD_RE.search(str(r.get("detail", "")))
            if m:
                try:
                    spread = max(spread, float(m.group(1)))
                except ValueError:
                    pass
        mtime = os.path.getmtime(path)
        entry = {
            "root": root_name,
            "run_id": run_id,
            "path": path,
            "ts": doc.get("started_at") or _iso(mtime),
            "tag": doc.get("tag") or first.get("tag") or "",
            "target": first.get("target") or "",
            "model": first.get("model") or "",
            "suites": tests,
            "status": status,
            "schema_version": doc.get("schema_version", 1),
            "engine": next((r.get("engine") for r in rows if r.get("engine")), "") or "",
            "rows": len(rows),
            "metrics": metrics(rows),
            "max_spread_pct": round(spread, 1),
            "warnings": [],
        }
        if status == "legacy":
            entry["warnings"].append("legacy record without schema_version")
        return entry

    def get(self, root: str, run_id: str) -> tuple[dict | None, dict | None]:
        names = self.root_names()
        parts = root.split("/")
        base_path = names.get(parts[0])
        if not base_path:
            return None, None
        root_path = os.path.join(base_path, *parts[1:]) if len(parts) > 1 else base_path
        if not os.path.isdir(root_path):
            return None, None
        direct = os.path.join(root_path, f"run-{run_id}.json")
        candidates = [direct] if os.path.isfile(direct) else []
        if not candidates:
            for dirpath, dirnames, filenames in os.walk(root_path):
                dirnames[:] = [d for d in dirnames
                               if not d.startswith(".") and d != "__pycache__"]
                if f"run-{run_id}.json" in filenames:
                    candidates.append(os.path.join(dirpath, f"run-{run_id}.json"))
        if not candidates:
            return None, None
        path = candidates[0]
        try:
            doc = results.read_run(path)
        except Exception:
            return None, None
        entry = self._entry(root, path, doc, os.path.basename(path))
        return entry, doc

    def list(self, root: str | None = None, tag: str | None = None,
             model: str | None = None, target: str | None = None,
             suite: str | None = None, status: str | None = None,
             q: str | None = None, since: str | None = None,
             until: str | None = None, limit: int = 50, offset: int = 0,
             sort: str = "ts", order: str = "desc") -> dict:
        entries, warnings = self.scan()
        if root:
            roots = {x.strip() for x in root.split(",") if x.strip()}
            entries = [e for e in entries if any(
                e["root"] == r or e["root"].startswith(r + "/") for r in roots)]
        if tag:
            entries = [e for e in entries if e["tag"] == tag]
        if model:
            entries = [e for e in entries if model.lower() in e["model"].lower()]
        if target:
            entries = [e for e in entries if target.lower() in e["target"].lower()]
        if suite:
            entries = [e for e in entries if suite in e["suites"]]
        if status:
            entries = [e for e in entries if e["status"] == status]
        if since:
            entries = [e for e in entries if e["ts"] >= since]
        if until:
            entries = [e for e in entries if e["ts"] <= until]
        if q:
            needle = q.lower()
            entries = [e for e in entries if any(
                needle in str(e.get(k, "")).lower()
                for k in ("run_id", "tag", "model", "target", "engine"))]
        key = sort if sort in ("ts", "run_id") else "ts"
        if sort in ("prefill_tps", "decode_tps", "mtp_acc"):
            key = None
            entries.sort(key=lambda e: e["metrics"].get(sort) or 0,
                         reverse=(order != "asc"))
        if key:
            entries.sort(key=lambda e: e.get(key) or "", reverse=(order != "asc"))
        total = len(entries)
        page = entries[offset:offset + min(max(limit, 1), 500)]
        return {"runs": page, "total": total, "offset": offset,
                "limit": limit, "warnings": warnings,
                "roots": [{"name": n, "path": p} for n, p in self.root_names().items()]}

    def summary(self, group_by: str = "tag,model", metric: str | None = None,
                last: int | None = None, roots: list[str] | None = None) -> dict:
        entries, _ = self.scan()
        if roots:
            allowed = set(roots)
            entries = [e for e in entries if e["root"] in allowed or
                       any(e["root"].startswith(r + "/") for r in allowed)]
        rows = []
        for e in entries:
            _, doc = self.get(e["root"], e["run_id"])
            if not doc:
                continue
            for r in doc.get("rows", []):
                row = dict(r)
                row["root"] = e["root"]
                rows.append(row)
        return summary.pivot(rows, group_by=group_by, metric=metric, last=last)


def metrics(rows: list[dict]) -> dict:
    by: dict[str, list[float]] = {}
    for r in rows:
        try:
            value = float(r.get("value") or 0)
        except (TypeError, ValueError):
            continue
        by.setdefault(str(r.get("metric", "")), []).append(value)
    out = {}
    for name, vals in by.items():
        if not vals:
            continue
        out[name] = round(max(vals) if name == "health_ok" else statistics.median(vals), 3)
    return out


def list_run_files(root: str) -> list[str]:
    if not os.path.isdir(root):
        return []
    return sorted(glob.glob(os.path.join(root, "**", "run-*.json"), recursive=True))
