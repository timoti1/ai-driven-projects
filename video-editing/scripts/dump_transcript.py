#!/usr/bin/env python3
"""
dump_transcript.py -- the readable transcript of an episode, for the human.

work/speech.json is a word timeline; that is what the scripts need and what no
one can read.  This writes work/transcript.txt as ~30-second blocks with a
[MM:SS] stamp on each, which is the form the topic map is written from: one
pass down the file, a boundary per block of argument, an anchor per block.

  scripts/dump_transcript.py                # 30 s buckets
  scripts/dump_transcript.py --bucket 20    # finer
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project as PR                                              # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bucket", type=float, default=30.0,
                    help="seconds per line (default 30)")
    ap.add_argument("-o", "--out", default=None)
    PR.add_episode_flag(ap)
    a = ap.parse_args()
    PR.apply_episode_flag(a.episode)

    sp = json.load(open(PR.work("speech.json"), encoding="utf-8"))
    words = sp["words"]
    out = a.out or PR.work("transcript.txt")

    lines, buf, start = [], [], None
    for w in words:
        if start is None:
            start = w["t"]
        buf.append(w["w"])
        if w["t"] - start >= a.bucket:
            lines.append(f"[{int(start) // 60:02d}:{int(start) % 60:02d}] "
                         + " ".join(buf))
            buf, start = [], None
    if buf:
        lines.append(f"[{int(start) // 60:02d}:{int(start) % 60:02d}] "
                     + " ".join(buf))

    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    dur = words[-1]["t"] if words else 0
    print(f"{len(words)} words, {dur / 60:.1f} min -> {len(lines)} blocks "
          f"of {a.bucket:.0f} s -> {out}")


if __name__ == "__main__":
    main()
