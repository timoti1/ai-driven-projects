#!/usr/bin/env python3
"""
make_delivery.py -- the file you actually upload, named like the lecture.

`render/final.mp4` is a working name: it is what every script reads and what
`verify_output.py` checks.  The file that goes to YouTube has to be findable in a
folder of a hundred downloads, so it carries the same name the lecture has on
the channel:

    LearnToCode - Теоретическая часть - 03. Метаданные. Этапы ETL-процесса.
    Отличие ETL от ELT [монтаж 1ч44м].mp4

Built from `edit/topics.json` (`channel`, `lesson`, `title`) plus the real
duration of `render/final.mp4`, so the "[монтаж 1ч44м]" suffix cannot disagree
with the file.  The name is sanitised for every filesystem this project is copied
to and truncated to the 255-**byte** limit that ext4 enforces (a Cyrillic letter
is two bytes, so counting characters is wrong).

The delivery copy is a hardlink when possible: the same inode under two names, no
extra disk, and the checksum cannot drift from the master.  On a different
filesystem it falls back to a copy and says so.

Usage:
  scripts/make_delivery.py                 # -> episodes/<EP>/render/<name>.mp4
  scripts/make_delivery.py --dir /path     # somewhere else
  scripts/make_delivery.py --copy          # copy instead of hardlink
"""
import argparse
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project as PR                                              # noqa: E402

MAX_BYTES = 255
# Characters Windows and some samba shares reject; the course is copied between
# machines, so the name has to be legal on all of them.
BAD = {"/": "-", "\\": "-", ":": " -", "*": "", "?": "", '"': "", "<": "", ">": "",
       "|": "-", "\n": " ", "\t": " "}


def duration_of(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of",
                        "default=noprint_wrappers=1:nokey=1", path],
                       capture_output=True, text=True)
    return float(p.stdout.strip())


def human_len(seconds):
    """6262 s -> '1ч44м' (the suffix the first episode was delivered with)."""
    m = int(round(seconds / 60))
    h, m = divmod(m, 60)
    return f"{h}ч{m:02d}м" if h else f"{m}м"


def sanitise(text):
    for bad, good in BAD.items():
        text = text.replace(bad, good)
    return re.sub(r"\s+", " ", text).strip()


def fit(name, ext=".mp4"):
    """
    Truncate the part before ' [' so the whole name stays under 255 BYTES.

    Ext4 limits a *file name* to 255 bytes, not characters, and a Cyrillic letter
    is two bytes in UTF-8: a title that looks fine at 160 characters can still be
    rejected at 320 bytes.
    """
    if len((name + ext).encode("utf-8")) <= MAX_BYTES:
        return name + ext
    head, _, tail = name.partition(" [")
    tail = ("[" + tail) if tail else ""
    budget = MAX_BYTES - len((tail + ext).encode("utf-8")) - len("…".encode())
    while head and len(head.encode("utf-8")) > budget:
        head = head[:-1]
    return head.rstrip(" .,-") + "…" + tail + ext


def delivery_name(meta, seconds):
    channel = sanitise(meta.get("channel", "LearnToCode"))
    lesson = sanitise(meta.get("lesson", ""))
    title = sanitise(meta.get("title", ""))
    core = " - ".join(x for x in (channel, lesson) if x)
    if title:
        core = f"{core}. {title}" if core else title
    return fit(f"{core} [монтаж {human_len(seconds)}]")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=None,
                    help="where to put the delivery copy (default: <episode>/render)")
    ap.add_argument("--copy", action="store_true", help="copy instead of hardlink")
    PR.add_episode_flag(ap)
    a = ap.parse_args()
    PR.apply_episode_flag(a.episode)
    print(PR.banner("make_delivery"))

    meta = __import__("json").load(open(PR.edit("topics.json"), encoding="utf-8"))
    master = PR.render("final.mp4")
    if not os.path.exists(master):
        sys.exit(f"no {master} yet -- run scripts/render.py first")
    seconds = duration_of(master)
    name = delivery_name(meta, seconds)
    out_dir = a.dir or PR.render()
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, name)

    if os.path.exists(out) and os.path.samefile(out, master):
        os.remove(out)
    elif os.path.exists(out):
        os.remove(out)
    linked = False
    if not a.copy:
        try:
            os.link(master, out)
            linked = True
        except OSError:
            pass
    if not linked:
        shutil.copy2(master, out)

    nbytes = len(name.encode("utf-8"))
    print(f"{'hardlink' if linked else 'copy'}: {name}")
    print(f"  {nbytes} bytes of name (limit {MAX_BYTES}), "
          f"{seconds / 60:.1f} min of video")
    if linked:
        st = os.stat(master)
        print(f"  same inode as final.mp4 ({st.st_ino}), no extra disk used")
    else:
        print(f"  {os.path.getsize(out) / 2**20:.0f} MiB copied")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
