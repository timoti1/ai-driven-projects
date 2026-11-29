#!/usr/bin/env python3
"""Summarize perf-bench results into a markdown pivot table."""
import argparse
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from perfbench import summary, util  # noqa: F401  - import applies force_utf8()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "runs.csv"))
    ap.add_argument("--group-by", default="tag,model", help="columns to pivot on: any of " + ",".join(summary.COLS))
    ap.add_argument("--metric", help="only this metric (default: all)")
    ap.add_argument("--last", type=int, help="keep only the N most recent run ids")
    ap.add_argument("--out", help="also write markdown here (default: <csv dir>/summary.md)")
    args = ap.parse_args()
    if not os.path.isfile(args.csv):
        print(f"no results file: {args.csv}", file=sys.stderr)
        return 2
    with open(args.csv, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    result = summary.pivot(rows, group_by=args.group_by, metric=args.metric, last=args.last)
    text = result["markdown"]
    print(text)
    path = args.out or os.path.join(os.path.dirname(os.path.abspath(args.csv)), "summary.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"(written {path})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
