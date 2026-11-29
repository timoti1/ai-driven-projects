#!/usr/bin/env python3
"""
find_said.py -- where is a word said, and what is said in a window.

Topic rows in edit/topics.json must name a concept that is actually spoken in
their own window (docs/DECISIONS.md), so choosing boundaries means asking the
transcript two questions over and over:

  "when does he say 'экранирование'?"        -> find_said.py экранир
  "what is said between 1560 and 1700?"      -> find_said.py --window 1560 1700

The first answer decides the row's anchor; the second decides where the row
ends.  audit_titles.py then checks the whole map at once -- this script is for
choosing, that one is for proving.

Word matching is a case-insensitive prefix match on the auto-caption text, so
"экранир" catches экранировать / экранирования / экранированы.  Auto-CC spelling
is not reliable ("JSON" arrives as "сон", "Джейсон" and "g-сон" alike), which is
why a prefix is offered rather than a lemma.

Usage:
  find_said.py экранир [--context 40]
  find_said.py --window 1560 1700 [--every 20]
  find_said.py --count экранир
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project as PR                                              # noqa: E402


def tc(t):
    t = int(round(t))
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("word", nargs="?", help="prefix to look for, e.g. экранир")
    ap.add_argument("--window", nargs=2, type=float, metavar=("A", "B"),
                    help="print the text spoken between A and B seconds")
    ap.add_argument("--every", type=float, default=30.0,
                    help="seconds of text per line in --window mode (default 30)")
    ap.add_argument("--context", type=int, default=60,
                    help="words of context around each hit")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--count", action="store_true", help="print only how often")
    PR.add_episode_flag(ap)
    a = ap.parse_args()
    PR.apply_episode_flag(a.episode)

    sp = json.load(open(PR.work("speech.json"), encoding="utf-8"))
    words = sp["words"]

    if a.window:
        lo, hi = a.window
        seg = [w for w in words if lo <= w["t"] < hi]
        if not seg:
            sys.exit(f"no words between {tc(lo)} and {tc(hi)}")
        print(f"{tc(lo)}..{tc(hi)}  {len(seg)} words")
        bucket, line = lo, []
        for w in seg:
            if w["t"] >= bucket:
                print(f"  [{tc(bucket)}] " + " ".join(line))
                line, bucket = [], bucket + a.every
            line.append(w["w"])
        if line:
            print(f"  [{tc(bucket)}] " + " ".join(line))
        return

    if not a.word:
        sys.exit(__doc__)
    pat = re.compile(re.escape(a.word), re.I)
    hits = [i for i, w in enumerate(words) if pat.search(w["w"])]
    if a.count:
        print(f"{a.word!r}: {len(hits)} hits")
        return
    print(f"{a.word!r}: {len(hits)} hits, first {min(len(hits), a.limit)}")
    for i in hits[:a.limit]:
        lo = max(0, i - a.context // 2)
        ctx = " ".join(w["w"] for w in words[lo:i + a.context // 2])
        print(f"  {tc(words[i]['t'])}  …{ctx}…")


if __name__ == "__main__":
    main()
