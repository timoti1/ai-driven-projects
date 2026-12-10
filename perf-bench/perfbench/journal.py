"""Append-only per-job row journal and crash recovery."""
from __future__ import annotations

import glob
import json
import os

from perfbench import results


class Journal:
    def __init__(self, out_dir: str, run_id: str):
        os.makedirs(out_dir, exist_ok=True)
        self.path = os.path.join(out_dir, f".job-{run_id}.jsonl")
        self.run_id = run_id
        self._fh = open(self.path, "a", encoding="utf-8")

    def append(self, row: dict) -> None:
        self._fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        self._fh.flush()
        os.fsync(self._fh.fileno())

    def close(self) -> None:
        if not self._fh.closed:
            self._fh.close()

    def rows(self) -> list[dict]:
        out = []
        try:
            with open(self.path, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        out.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        except FileNotFoundError:
            pass
        return out

    def discard(self) -> None:
        self.close()
        try:
            os.unlink(self.path)
        except FileNotFoundError:
            pass


def recover(out_dir: str, status: str = "partial") -> list[str]:
    """Finalize journals left by a crash, at any nesting depth."""
    recovered = []
    for path in sorted(glob.glob(os.path.join(out_dir, "**", ".job-*.jsonl"),
                                 recursive=True)):
        journal_dir = os.path.dirname(path)
        name = os.path.basename(path)[len(".job-"):-len(".jsonl")]
        target_json = os.path.join(journal_dir, f"run-{name}.json")
        if os.path.exists(target_json):
            try:
                os.unlink(path)
            except OSError:
                pass
            continue
        rows = []
        try:
            with open(path, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rows.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        except OSError:
            continue
        if not rows:
            continue
        tag = rows[0].get("tag", "recovered")
        results.save(rows, journal_dir, tag, name, meta={"recovered": True},
                     status=status)
        try:
            os.unlink(path)
        except OSError:
            pass
        recovered.append(name)
    return recovered
