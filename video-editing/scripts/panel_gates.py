#!/usr/bin/env python3
"""
panel_gates.py -- decide when the dashboard may be drawn.

The dashboard lives in a column on the right edge, over what is *usually*
empty canvas margin. It is not empty for the whole lecture: measured on this
recording, between roughly 14:40 and 21:45 of the source the lecturer opens a
browser and a web page occupies exactly that column (up to 47% of its pixels),
and a couple of web pages appear later. Covering those with a 80%-opaque panel
would smother content the lecturer is showing.

So visibility is data-driven: measure per-frame how much ink sits under the
panel footprint, treat frames above a threshold as occupied, and emit time
ranges (in EDITED seconds) where the panel may be drawn.  render.py folds
those ranges into every dashboard filter's `enable` expression.

Occupancy is measured from work/thumbs2fps.npy (2 fps greyscale thumbnails
produced by analyze_motion.py), mapped through the kept intervals of
edit/cuts.json so the gates line up with the edited timeline.

  python scripts/panel_gates.py
  python scripts/panel_gates.py --ink-pct 1.5 --pad 1.0 --min-visible 6
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project as PR                                              # noqa: E402

ROOT = PR.ROOT


def load_panel_box():
    st = PR.load_style()
    d = st.get("dashboard", {})
    return (d.get("panel_x", 1600), d.get("panel_w", 320),
            d.get("panel_y", 112), d.get("panel_h", 896))


def style_gates():
    """
    Gate thresholds from edit/style.json, so the dashboard's behaviour is tuned
    in the same file as its appearance.  Falls back to the values that produced
    the verified episode-1 gates when a key is absent.
    """
    d = {}
    try:
        st = PR.load_style()
        d = st.get("dashboard", {})
    except (OSError, ValueError):
        pass
    return {
        "ink_pct": float(d.get("visible_ink_share", 0.015)) * 100.0,
        "pad": float(d.get("gate_pad_source", 1.0)),
        "merge": float(d.get("gate_merge_source", 4.0)),
        "min_visible": float(d.get("gate_min_visible_source", 6.0)),
        "min_hidden": float(d.get("gate_min_hidden_source", 2.0)),
        "motion": float(d.get("gate_motion", 0.15)),
        "motion_window": float(d.get("gate_motion_window", 15.0)),
        "structure_lock": float(d.get("gate_structure_lock", 25.0)),
        "structure_spread": float(d.get("gate_structure_spread", 90.0)),
    }



def merge(ranges, gap):
    """Merge [a,b] ranges that are within `gap` seconds of each other."""
    out = []
    for a, b in sorted(ranges):
        if out and a - out[-1][1] <= gap:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return out


def complement(ranges, total):
    out, cur = [], 0.0
    for a, b in ranges:
        if a > cur:
            out.append([cur, min(a, total)])
        cur = max(cur, b)
    if cur < total:
        out.append([cur, total])
    return [[a, b] for a, b in out if b > a]


def main():
    g = style_gates()
    ap = argparse.ArgumentParser()
    ap.add_argument("--ink-pct", type=float, default=g["ink_pct"],
                    help="hide the panel when more than this %% of its area is ink")
    ap.add_argument("--pad", type=float, default=g["pad"],
                    help="seconds added around each occupied stretch")
    ap.add_argument("--merge", type=float, default=g["merge"],
                    help="merge occupied stretches separated by less than this")
    ap.add_argument("--min-visible", type=float, default=g["min_visible"],
                    help="ignore clear stretches shorter than this (anti-flicker)")
    ap.add_argument("--min-hidden", type=float, default=g["min_hidden"],
                    help="ignore occupied stretches shorter than this")
    ap.add_argument("--motion", type=float, default=g["motion"],
                    help="mean thumbnail change (levels) that counts as activity")
    ap.add_argument("--motion-window", type=float, default=g["motion_window"],
                    help="seconds of slack around an activity, so an opening "
                         "window keeps the panel hidden while it opens")
    ap.add_argument("--structure-spread", type=float, default=g["structure_spread"],
                    help="luminance range (p95-p5) that marks a *picture* rather "
                         "than window chrome: only those are protected while still")
    ap.add_argument("--structure-lock", type=float, default=g["structure_lock"],
                    help="structure share (%%) dense enough to be protected even "
                         "when the picture is still (a full window or photo)")
    ap.add_argument("-o", "--out", default=PR.edit("panel_gates.json"))
    PR.add_episode_flag(ap)
    a = ap.parse_args()
    PR.apply_episode_flag(a.episode)
    print(PR.banner("panel_gates"))

    px, pw, py, ph = load_panel_box()
    th = np.load(PR.work("thumbs2fps.npy")).astype(np.int16)
    N, H, W = th.shape
    sx, sy = W / 1920.0, H / 1080.0
    x0, x1 = int(px * sx), int((px + pw) * sx)
    y0, y1 = int(py * sy), int((py + ph) * sy)
    if x1 <= x0 + 1 or y1 <= y0 + 1:
        raise SystemExit("panel footprint smaller than one thumbnail pixel")

    cuts = json.load(open(PR.edit("cuts.json"), encoding="utf-8"))
    kept = cuts["kept"]
    total = cuts["edited_duration"]

    # Occupancy of the panel footprint, per thumbnail frame (2 fps).
    #
    # "Ink" used to mean "pixels darker than 110", which only finds *dark*
    # content.  A light-coloured dialog (Paint's property sheets are pale blue)
    # has almost no dark pixels, so the panel sat on top of it: measured, at
    # edited t=7110 s the panel was drawn over an open "Background" dialog and
    # its first row landed on the dialog's own text.
    #
    # The obvious fix -- "hide wherever the column is not white" -- is too eager:
    # the lecturer sometimes fills the canvas with a flat light blue, and the
    # panel is perfectly readable there (measured 0.0 % structure).  What the
    # panel must not cover is *structure*: text, edges, a dialog frame, a photo.
    # So occupancy is the share of the footprint that deviates from the rect's
    # own median luminance -- a flat area of any colour scores ~0, a dialog or a
    # picture scores tens of percent.
    rect = th[:, y0:y1, x0:x1].astype(np.float32)
    med = np.median(rect, axis=(1, 2), keepdims=True)
    struct = (np.abs(rect - med) > 25).mean(axis=(1, 2)) * 100.0

    # Structure alone is not "the lecturer is using this area": a browser window
    # left open for 40 minutes is full of structure and completely static, and
    # switching the panel off for those 40 minutes is not what the panel is for
    # (episode 1: 44 % of the episode hidden, one continuous 39-minute stretch
    # over an idle window).
    #
    # So occupancy needs *activity* as well:
    #   structure in this frame, and
    #   the rectangle changed recently (within gate_motion_window seconds), or
    #   the structure is so dense that it can only be a full window/photo, which
    #   stays protected even while it is still.
    motion = np.zeros(len(rect), dtype=np.float32)
    motion[1:] = np.abs(np.diff(rect, axis=0)).mean(axis=(1, 2))
    active = motion > a.motion

    # widen activity by +-gate_motion_window, so opening a window hides the panel
    # while it is being opened, not only on the frame that changed
    span = max(1, int(round(a.motion_window * 2.0)))     # thumbnails are 2 fps
    if active.any():
        padded = np.convolve(active.astype(np.float32), np.ones(span), mode="same") > 0
    else:
        padded = active

    # The lock protects *pictures*, not window chrome.  An open Paint property
    # sheet is dense structure with a narrow luminance range (measured spread
    # 36-37 levels); a photo or a player covers the whole range (255).  Without
    # this distinction a dialog left open for 41 minutes switched the panel off
    # for 41 minutes (episode 3: 48 % of the episode), which is the same
    # complaint as before, one UI element later.
    spread = (np.percentile(rect, 95, axis=(1, 2))
              - np.percentile(rect, 5, axis=(1, 2)))
    locked = (struct > a.structure_lock) & (spread > a.structure_spread)
    occupied = (struct > a.ink_pct) & (padded | locked)
    hot = np.where(occupied)[0]
    occ_src = [[s / 2.0 - a.pad, (e + 1) / 2.0 + a.pad] for s, e in
               [(int(g[0]), int(g[-1])) for g in
                np.split(hot, np.where(np.diff(hot) > a.merge * 2)[0] + 1)]] if len(hot) else []
    occ_src = merge([(max(s, 0.0), min(e, cuts["source_duration"])) for s, e in occ_src], a.merge)

    # source time -> edited time, interval by interval
    occ_ed = []
    off = 0.0
    for ks, ke in kept:
        kd = ke - ks
        for os_, oe in occ_src:
            lo, hi = max(os_, ks), min(oe, ke)
            if hi > lo:
                occ_ed.append([off + (lo - ks), off + (hi - ks)])
        off += kd
    occ_ed = merge(occ_ed, 0.5)
    occ_ed = [[s, e] for s, e in occ_ed if e - s >= a.min_hidden]

    vis = [r for r in complement(occ_ed, total) if r[1] - r[0] >= a.min_visible]
    vis = merge(vis, 0.001)
    hid = complement(vis, total)

    hidden_s = sum(e - s for s, e in hid)
    json.dump({
        "_comment": [
            "When the dashboard may be drawn, in EDITED seconds.",
            "Generated by scripts/panel_gates.py from measured right-column",
            "occupancy; render.py multiplies these ranges into every",
            "dashboard filter's enable expression.",
            "Short stretches are swallowed so the panel never flickers.",
        ],
        "ink_pct": a.ink_pct, "pad": a.pad, "merge": a.merge,
        "motion": a.motion, "motion_window": a.motion_window,
        "structure_lock": a.structure_lock,
        "structure_spread": a.structure_spread,
        "min_visible": a.min_visible, "min_hidden": a.min_hidden,
        "edited_duration": total,
        "visible": [[round(s, 3), round(e, 3)] for s, e in vis],
        "hidden": [[round(s, 3), round(e, 3)] for s, e in hid],
    }, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    print(f"panel footprint x>={px} w={pw} y>={py} h={ph}")
    print(f"structure > {a.ink_pct}% and (motion > {a.motion} within "
          f"{a.motion_window}s, or structure > {a.structure_lock}% with "
          f"spread > {a.structure_spread}) -> "
          f"{len(hot)} of {N} frames occupied "
          f"({hot.size / N * 100:.2f}%)")
    print(f"{len(vis)} visible / {len(hid)} hidden range(s); "
          f"panel hidden {hidden_s:.1f}s of {total:.1f}s "
          f"({hidden_s / total * 100:.2f}%) -> {a.out}")
    for s, e in hid:
        print(f"   hidden {s:8.1f}..{e:8.1f}  ({e - s:6.1f}s)")


if __name__ == "__main__":
    main()
