#!/usr/bin/env python3
"""
project.py -- where the files for one episode live, and which episode that is.

One repo, many episodes.  The code, the fonts and the house style are shared;
everything that belongs to a single recording lives in its own folder, so
re-cutting episode 01 can never overwrite episode 02's plan or output:

    <root>/style.json                 house style (palette, geometry, encode)
    <root>/episode.txt                the episode to work on, one line
    <root>/episodes/<name>/edit/      topics.json, cuts.json, topics_edited.json,
                                      panel_gates.json, stats.json
    <root>/episodes/<name>/source/    <video_id>.mp4/.ru.vtt/.info.json
    <root>/episodes/<name>/work/      speech.json, rms.npy, thumbs2fps.npy, ...
    <root>/episodes/<name>/render/    audio_cut.wav, content.mp4, final.mp4
    <root>/episodes/<name>/logs/      ffmpeg logs for this episode

Which episode:  $VIDPROJ_EPISODE  wins, otherwise episode.txt.  For one run:

    VIDPROJ_EPISODE=02-formats .venv/bin/python scripts/build_plan.py

To switch permanently, change episode.txt.  Nothing else in the tree records
the choice, so no config file is left pointing at a finished episode.

A per-episode look-alike override is possible: episodes/<name>/edit/style.json
is deep-merged over the shared style.json, key by key.  Use it only when a
recording genuinely needs a different geometry (a wider slide, say); colours
and fonts are house style and stay shared.

An old single-episode checkout (edit/, source/, ... at the root, no episodes/)
still works: EP falls back to the root.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPISODES = os.path.join(ROOT, "episodes")
ENV = "VIDPROJ_EPISODE"


def available():
    if not os.path.isdir(EPISODES):
        return []
    return sorted(d for d in os.listdir(EPISODES)
                  if os.path.isdir(os.path.join(EPISODES, d)))


def episode_name():
    """The active episode: $VIDPROJ_EPISODE, else episode.txt, else the only one."""
    name = os.environ.get(ENV, "").strip()
    if not name:
        p = os.path.join(ROOT, "episode.txt")
        if os.path.exists(p):
            name = open(p, encoding="utf-8").read().strip()
    if not name and len(available()) == 1:
        name = available()[0]
    if not name:
        sys.exit(f"which episode? set {ENV} or write the name in episode.txt\n"
                 f"  available: {', '.join(available()) or '(none yet)'}")
    ep = os.path.join(EPISODES, name)
    if not os.path.isdir(ep):
        sys.exit(f"{ENV}={name!r} is not an episode: {ep} does not exist\n"
                 f"  available: {', '.join(available()) or '(none yet)'}\n"
                 f"  mkdir -p episodes/{name}/{'{edit,source,work,render,logs}'}")
    return name


NAME = episode_name() if os.path.isdir(EPISODES) else "(root layout)"
EP = os.path.join(EPISODES, NAME) if os.path.isdir(EPISODES) else ROOT


def ep(*parts):
    """A file belonging to this episode: ep('edit','cuts.json')."""
    return os.path.join(EP, *parts)


def root(*parts):
    """A file shared by every episode: root('fonts','Manrope-Semibold.ttf')."""
    return os.path.join(ROOT, *parts)


def log(name):
    """Path for a log file of this episode; the log folder is created on demand."""
    d = os.path.join(EP, "logs")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, name)


def work(*parts):
    d = os.path.join(EP, "work")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, *parts)


def render(*parts):
    d = os.path.join(EP, "render")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, *parts)


def source(*parts):
    d = os.path.join(EP, "source")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, *parts)


def edit(*parts):
    d = os.path.join(EP, "edit")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, *parts)


def _merge(base, over):
    """Dicts merge key by key, everything else is replaced.  A key starting with
    '_' is documentation; it is still overwritten, so an override documents itself."""
    out = dict(base)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


def load_style():
    """House style.json, with episodes/<name>/edit/style.json merged on top."""
    style = {}
    p = root("style.json")
    if os.path.exists(p):
        style = json.load(open(p, encoding="utf-8"))
    elif os.path.exists(edit("style.json")):          # old single-episode layout
        style = json.load(open(edit("style.json"), encoding="utf-8"))
    over = ep("edit", "style.json")
    if os.path.exists(over) and os.path.exists(p):
        style = _merge(style, json.load(open(over, encoding="utf-8")))
    return style


def style_stamp():
    """Newest mtime among the style files, for 'is this output stale?' checks.

    A generated file (panel_plate.png) has to be rebuilt when either the house
    style or the episode's own override changes, so the comparison is against
    the newer of the two, not against the shared file alone.
    """
    times = []
    for p in (root("style.json"), ep("edit", "style.json")):
        if os.path.exists(p):
            times.append(os.path.getmtime(p))
    return max(times) if times else 0.0


def add_episode_flag(ap):
    """Add --episode to an ArgumentParser.  Call apply_episode_flag(a.episode)
    first thing in main(), before any path is used."""
    ap.add_argument("--episode", default=None, metavar="NAME",
                    help=f"episode folder under episodes/ (now: {NAME}). Sets "
                         f"{ENV} and re-executes, so module-level paths in every "
                         f"imported script resolve from the one place")


def apply_episode_flag(name):
    if not name or name == NAME:
        return
    os.environ[ENV] = name
    os.execv(sys.executable, [sys.executable] + sys.argv)


def banner(tag="project"):
    """One line naming the episode, printed by every script that writes a file.
    Without it a log from episode 02 is indistinguishable from one from 01."""
    return f"[{tag}] episode={NAME}  ->  {EP}"


if __name__ == "__main__":
    print(banner())
    print("  available:", ", ".join(available()) or "(none)")
    print("  style:", root("style.json") if os.path.exists(root("style.json"))
          else "(none)")
