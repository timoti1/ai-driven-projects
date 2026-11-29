"""Result pivots, spread flags and markdown rendering shared by all clients."""
from __future__ import annotations

import statistics

COLS = ("tag", "model", "target", "variant", "root")


def _label(row: dict, groups: list[str]) -> str:
    return " | ".join((str(row.get(g) or "-") for g in groups)) or "all"


def pivot(rows: list[dict], group_by: str = "tag,model", metric: str | None = None,
          last: int | None = None) -> dict:
    groups = [g.strip() for g in group_by.split(",") if g.strip() in COLS]
    if not groups:
        groups = ["tag", "model"]
    if last:
        run_ids = sorted({r.get("run_id", "") for r in rows})[-last:]
        rows = [r for r in rows if r.get("run_id", "") in run_ids]
    if metric:
        rows = [r for r in rows if r.get("metric") == metric]

    cells: dict[tuple, dict[str, list[float]]] = {}
    labels: list[str] = []
    for r in rows:
        try:
            value = float(r.get("value") or 0)
        except (TypeError, ValueError):
            continue
        label = _label(r, groups)
        if label not in labels:
            labels.append(label)
        key = (r.get("test", ""), r.get("phase", ""),
               int(float(r.get("depth") or 0)), r.get("metric", ""))
        cells.setdefault(key, {}).setdefault(label, []).append(value)

    keys = []
    for key in sorted(cells):
        test, phase, depth, metric_name = key
        values = cells[key]
        best = max((max(v) for v in values.values() if v), default=0)
        out_cells = []
        for label in labels:
            vs = values.get(label)
            if not vs:
                out_cells.append({"label": label, "median": None,
                                  "spread_pct": None, "n": 0, "best": False})
                continue
            med = statistics.median(vs)
            spread = (max(vs) - min(vs)) / med * 100 if med else 0.0
            out_cells.append({
                "label": label, "median": round(med, 2), "min": round(min(vs), 2),
                "max": round(max(vs), 2), "spread_pct": round(spread, 1),
                "n": len(vs), "best": bool(med == best and len(labels) > 1),
                "low_confidence": bool(spread > 10 and len(vs) > 1),
            })
        keys.append({"test": test, "phase": phase, "depth": depth,
                     "metric": metric_name, "cells": out_cells})
    return {"labels": labels, "keys": keys,
            "markdown": markdown(labels, keys)}


def markdown(labels: list[str], keys: list[dict]) -> str:
    out = ["| test | phase | depth | metric | " + " | ".join(labels) + " |",
           "|---|---|---|---|" + "---|" * len(labels)]
    for item in keys:
        cols = []
        for cell in item["cells"]:
            if cell["median"] is None:
                cols.append("")
                continue
            value = f"{cell['median']:.1f}"
            if cell.get("best"):
                value = f"**{value}**"
            if cell.get("low_confidence"):
                value += " ⚠"
            cols.append(value)
        out.append(f"| {item['test']} | {item['phase']} | {item['depth']} | "
                   f"{item['metric']} | " + " | ".join(cols) + " |")
    out.append("\n`⚠` - spread over 10% between repetitions: raise `--reps`, or look for")
    out.append("contention from another workload before trusting the number.")
    return "\n".join(out) + "\n"
