#!/usr/bin/env python3
"""
make_description.py -- generate the YouTube description from the episode's own data.

The description is an artifact of the edit, not a piece of marketing prose.  It is
generated from `edit/topics_edited.json` (the topic map as it appears on the
dashboard) plus the links in `edit/style.json`, for three reasons:

  1. The timestamps must be the EDITED timeline.  The dashboard shows edited
     seconds; the source file is ~338 s longer.  A description written from the
     source timestamps points at the wrong minute in the uploaded video.
  2. The topic list has to agree with the panel and with the outro recap, or the
     three disagree and one of them is wrong.  Deriving it from topics.json makes
     agreement the only possible outcome.
  3. The links change rarely and belong in one place (style.json/publish).

Usage:
  make_description.py                       # print to stdout
  make_description.py --out work/desc.txt   # write a file (for yt-dlp/YouTube upload)
  make_description.py --json                # machine-readable, for verify_output.py

The output is checked: every topic must appear exactly once with its edited
timestamp, and the outro recap lines must be a subset of the list.
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import project as PR                                              # noqa: E402


def tc(sec):
    """YouTube timestamp: MM:SS under an hour, H:MM:SS above (what YouTube links)."""
    s = int(round(sec))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60:02d}:{s % 60:02d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", help="write to this file instead of stdout")
    ap.add_argument("--json", action="store_true", help="emit JSON instead of text")
    ap.add_argument("--publish", action="store_true",
                    help="omit links with no URL instead of printing the placeholder. "
                         "The placeholder is a blocking warning for a human, not text to "
                         "upload: run without the flag, decide about each missing link, "
                         "then run with it. It never drops the section silently -- it "
                         "prints what it left out.")
    PR.add_episode_flag(ap)
    a = ap.parse_args()
    PR.apply_episode_flag(a.episode)
    print(PR.banner("make_description"), file=sys.stderr)

    style = PR.load_style()
    src = json.load(open(PR.edit("topics.json"), encoding="utf-8"))
    ed = json.load(open(PR.edit("topics_edited.json"), encoding="utf-8"))
    dl = style.get("publish") or style.get("delivery", {})
    links = dl.get("links", {})
    info_path = PR.source(f"{src['video_id']}.info.json")
    info = json.load(open(info_path, encoding="utf-8")) if os.path.exists(info_path) else {}

    topics = ed["topics"]
    if not topics:
        raise SystemExit("edit/topics_edited.json has no topics -- run build_plan.py first")

    # The panel row and the description line are the same string; the recap flag
    # marks the ones the outro card repeats.
    chapters = [{"t": t["start"], "title": t["title"], "recap": bool(t.get("recap"))}
                for t in topics]

    # YouTube only turns a timestamp into a chapter marker when the first line is
    # 0:00 and there are at least three, so the list has to start at zero.
    if chapters and chapters[0]["t"] > 1.0:
        chapters.insert(0, {"t": 0, "title": "Начало", "recap": False})

    title = src.get("title") or info.get("title", "")
    lines = []
    intro = dl.get("description_intro", "")
    if intro:
        lines.append(intro.strip())
        lines.append("")

    lines.append("Темы выпуска")
    lines.append("")
    for c in chapters:
        lines.append(f"{tc(c['t'])} {c['title']}")
    lines.append("")

    if dl.get("description_ai_credit", True):
        # the same two pieces the outro card draws, joined for plain text: cards
        # holds the credit, publish only decides whether the description repeats it.
        # (It used to read publish.footer_text, a key that did not exist -- the
        # description carried a blank line where the credit should have been.)
        card = style.get("cards", {})
        credit = " ".join(p.strip() for p in
                          (card.get("footer_text", ""), card.get("footer_url", "")) if p.strip())
        if credit:
            lines.append(credit)
            lines.append("")

    dropped = []
    if links:
        block = []
        for label in dl.get("link_order", list(links)):
            url = links.get(label)
            if url:
                block.append(f"{label}: {url}")
            elif a.publish:
                dropped.append(label)
            else:
                block.append(f"{label}: <не задано — заполните publish.links в edit/style.json>")
        if block:
            lines.append("Ссылки")
            lines.append("")
            lines.extend(block)
            lines.append("")
        elif dropped:
            lines.append("Ссылки")
            lines.append("")
            lines.append(", ".join(dropped) + ": <ссылок нет>")
            lines.append("")

    foot = dl.get("description_footer", "")
    if foot:
        lines.append(foot.strip())
        lines.append("")

    src_dur = float(ed.get("edited_duration", 0))
    meta = dl.get("description_meta", True)
    if meta:
        cuts = json.load(open(PR.edit("cuts.json"), encoding="utf-8")) \
            if os.path.exists(PR.edit("cuts.json")) else {}
        # removed_seconds is the key build_plan.py writes; an earlier version of
        # this line read "removed_duration", which no file has ever contained, so
        # the sentence silently disappeared from every description.  Deriving it
        # from the two durations makes the line impossible to lose.
        removed = cuts.get("removed_seconds")
        if removed is None and cuts.get("source_duration"):
            removed = float(cuts["source_duration"]) - float(cuts.get("edited_duration",
                                                                       src_dur))
        lines.append("---")
        lines.append(f"Длительность: {tc(src_dur)}")
        if removed and removed > 1:
            lines.append(f"Вырезано пауз и оговорок: {removed:.0f} с "
                         f"({cuts.get('n_cuts', 0)} склеек)")
        lines.append(f"Оригинал: {info.get('channel', src.get('channel', ''))}, "
                     f"{info.get('title', title)}")

    text = "\n".join(lines).strip() + "\n"

    # 10000 chars is YouTube's hard limit; a long topic map can approach it.
    if len(text) > 10000:
        raise SystemExit(f"description is {len(text)} chars, YouTube allows 10000 -- "
                         "shorten publish.description_intro/footer")

    if a.json:
        json.dump({"chars": len(text), "chapters": chapters,
                   "recap_in_list": sum(1 for c in chapters if c["recap"]),
                   "links_missing": [k for k, v in links.items() if not v],
                   "description": text},
                  open(a.out, "w", encoding="utf-8") if a.out else sys.stdout,
                  ensure_ascii=False, indent=2)
    elif a.out:
        open(a.out, "w", encoding="utf-8").write(text)
        print(f"{len(text)} chars, {len(chapters)} chapters -> {a.out}"
              + (f"; --publish omitted: {', '.join(dropped)}" if dropped else ""))
    else:
        sys.stdout.write(text)
        print(f"\n[{len(text)} chars, {len(chapters)} chapters, "
              f"{sum(1 for c in chapters if c['recap'])} of them are recap lines]")


if __name__ == "__main__":
    main()
