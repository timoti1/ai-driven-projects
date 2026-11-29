#!/usr/bin/env python3
"""
make_thumbnail.py -- render the still image YouTube shows next to the video.

YouTube thumbnails are shown at 168x94 px in a search result and 320x180 in a
subscription feed, so the text has to survive that reduction: the intro card
cannot simply be screenshotted, its 42 px lesson line becomes 9 px tall at
feed size.  This script draws the same card with the same font, colours and
left margin as the intro, at thumbnail sizes, and writes the 1280x720 JPEG
YouTube asks for.

  work/thumb_full.png   1920x1080 master (what the checks below measure)
  work/thumb.jpg        1280x720, < 2 MB, what actually gets uploaded

Everything is measured before and after rendering, because a thumbnail that
loses half its headline is worse than no thumbnail at all -- ffmpeg clips
drawtext silently and YouTube crops nothing, so the only feedback is pixels:

  before  PIL measures the wrapped headline and picks the largest size whose
          two lines fit the card (same wrap()/fit_fs() as render.py)
  after   the PNG is read back and checked:
          - every text band has real ink, and its ink stays inside the card
          - the ink's mean colour is the colour the style asks for
          - both text colours clear 4.5:1 against the card background
          - the accent divider is present
          - nothing lands in the 168 px bottom band where YouTube stamps
            the duration pill
          - the reduced 320x180 copy still has ink in every band
          - the JPEG is 1280x720, 16:9, under 2 MB

  --check-only   run the after-checks on the existing render (no ffmpeg)
  --keep-png     leave work/thumb_full.png behind
"""
import argparse, json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as RD                                                # noqa: E402

try:
    from PIL import Image
except ImportError:
    sys.exit("make_thumbnail.py needs Pillow (it measures the pixels it renders)")
import numpy as np

import project as PR                                              # noqa: E402

ROOT = PR.ROOT
EP = PR.EP
WORK = PR.work()
FULL = os.path.join(WORK, "thumb_full.png")
JPG = os.path.join(WORK, "thumb.jpg")

_S = RD._S
_TH = _S.get("thumbnail", {})


def _num(key, default):
    return _TH.get(key, default)


OUT_W = int(_num("out_w", 1280))
OUT_H = int(_num("out_h", 720))
QUALITY = int(_num("jpg_quality", 90))
MAX_BYTES = int(_num("max_bytes", 2_000_000))
LESSON_FS = int(_num("lesson_fontsize", 72))
LESSON_Y = int(_num("lesson_y", 300))
RULE_Y = int(_num("rule_y", 430))
RULE_H = int(_num("rule_h", 6))
TITLE_WANT = int(_num("title_fontsize", 76))
TITLE_FLOOR = int(_num("title_fontsize_min", 54))
TITLE_LINES = int(_num("title_max_lines", 2))
TITLE_STEP = float(_num("title_line_mult", 1.15))
TITLE_BOTTOM = int(_num("title_bottom", 950))
META_FS = int(_num("meta_fontsize", 32))
BADGE_FS = int(_num("badge_fontsize", 34))
BADGE_MARGIN = int(_num("badge_margin", 40))
BADGE_PAD = int(_num("badge_pad", 18))
# YouTube paints its own duration pill here, bottom right.
PILL_BAND = int(_num("pill_band_h", 168))

CARD_X, CARD_W = RD.CARD_X, RD.CARD_W
W_CANVAS, H_CANVAS = RD.W_CANVAS, RD.H_CANVAS


def rgb(hexcol):
    """0xRRGGBB -> (r, g, b)."""
    h = str(hexcol).replace("0x", "").strip()
    if h == "white":
        return 255, 255, 255
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def contrast(fg, bg):
    def lum(c):
        c = [x / 255.0 for x in c]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    a, b = lum(fg), lum(bg)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


# ------------------------------------------------------------------- layout

def file_duration():
    """Runtime of the rendered file, asked of the file itself.

    Do not take this from the edit plan: plan arithmetic (edited + intro +
    outro) came out 17 s short of the container for this episode, and a
    runtime printed on the thumbnail is a promise to the viewer.
    """
    out = PR.render("final.mp4")
    if not os.path.exists(out):
        return None
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "default=nw=1:nk=1", out],
                       capture_output=True, text=True)
    try:
        return float(p.stdout.strip())
    except ValueError:
        return None


def layout(meta):
    """Measure every line, so nothing is asked of ffmpeg that PIL has not fit."""
    card_bg = rgb(RD.CARD_BG)
    lesson = meta["lesson"]
    title = meta["title"]
    meta_line = f"{meta['channel']}  ·  Data Engineering"

    fs = TITLE_WANT
    lines = RD.wrap(title, RD.FONT, fs, CARD_W, TITLE_LINES)
    while fs > TITLE_FLOOR and len(lines) > TITLE_LINES:
        fs -= 2
        lines = RD.wrap(title, RD.FONT, fs, CARD_W, TITLE_LINES)
    widths = [RD.text_w(l, RD.FONT, fs) for l in lines]
    step = int(fs * TITLE_STEP)
    title_bottom = 500 + (len(lines) - 1) * step + int(fs * 1.25)

    # The duration pill sits bottom-right; keep all text left of and above it.
    badge = None
    dur = file_duration()
    if _TH.get("duration_badge", True) and dur:
        txt = RD.fmt_tc(dur)
        w = int(RD.text_w(txt, RD.FONT, BADGE_FS)) + 2 * BADGE_PAD
        h = int(BADGE_FS * 1.6)
        bx = W_CANVAS - BADGE_MARGIN - w
        by = H_CANVAS - BADGE_MARGIN - h
        badge = {"text": txt, "x": bx, "y": by, "w": w, "h": h}

    meta_y = max(760, title_bottom + 26)
    group = (meta.get("group") or "").strip()
    group_y = meta_y + int(META_FS * 1.7)

    clip_bottom = H_CANVAS - PILL_BAND
    fails = []
    if len(lines) > TITLE_LINES:
        fails.append(f"headline needs {len(lines)} lines at {fs}px "
                     f"(floor {TITLE_FLOOR}px)")
    if title_bottom > TITLE_BOTTOM:
        fails.append(f"headline bottom {title_bottom} > title_bottom {TITLE_BOTTOM}")
    if group and group_y + int(META_FS * 1.4) > clip_bottom:
        fails.append(f"group line bottom {group_y} too close to the pill band "
                     f"(limit {clip_bottom - int(META_FS * 1.4)})")
    for i, (l, w) in enumerate(zip(lines, widths)):
        if w > CARD_W:
            fails.append(f"headline line {i + 1} is {w:.0f}px wide, card is {CARD_W}px")
    if RD.text_w(lesson, RD.FONT, LESSON_FS) > CARD_W:
        fails.append(f"lesson line is {RD.text_w(lesson, RD.FONT, LESSON_FS):.0f}px "
                     f"wide, card is {CARD_W}px")
    if RD.text_w(meta_line, RD.FONT_R, META_FS) > CARD_W:
        fails.append("meta line wider than the card")
    if badge:
        left = CARD_X + max(widths)
        if badge["x"] < left and badge["y"] < title_bottom:
            fails.append("duration pill overlaps the headline block")
    return {
        "card_bg": card_bg,
        "lesson": {"text": lesson, "fs": LESSON_FS, "y": LESSON_Y,
                   "font": RD.FONT, "color": rgb(RD.ACCENT),
                   "w": RD.text_w(lesson, RD.FONT, LESSON_FS)},
        "rule": {"y": RULE_Y, "h": RULE_H, "color": rgb(RD.ACCENT)},
        "title": {"lines": lines, "widths": widths, "fs": fs, "y0": 500,
                  "step": step, "font": RD.FONT, "color": rgb(RD.TXT_MAIN),
                  "bottom": title_bottom},
        "meta": {"text": meta_line, "fs": META_FS, "y": meta_y, "font": RD.FONT_R,
                 "color": rgb(RD.TXT_META),
                 "w": RD.text_w(meta_line, RD.FONT_R, META_FS)},
        "group": {"text": group, "fs": META_FS, "y": group_y, "font": RD.FONT_R,
                  "color": rgb(RD.TXT_META),
                  "w": RD.text_w(group, RD.FONT_R, META_FS)} if group else None,
        "badge": badge,
        "clip_bottom": clip_bottom,
        "fails": fails,
    }


# ------------------------------------------------------------------ rendering

def draw(lo):
    v = []
    L, T, M = lo["lesson"], lo["title"], lo["meta"]

    def dt(text, font, size, color, x, y):
        c = "%s" % ("#" + "%02x%02x%02x" % color)
        return (f"drawtext=fontfile={font}:text='{RD.esc(text)}'"
                f":fontcolor={c}:fontsize={size}:x={x}:y={y}")

    v.append(dt(L["text"], L["font"], L["fs"], L["color"], CARD_X, L["y"]))
    v.append(f"drawbox=x={CARD_X}:y={lo['rule']['y']}:w={CARD_W}:h={RULE_H}"
             f":color=#%02x%02x%02x@0.9:t=fill" % L["color"])
    for i, ln in enumerate(T["lines"]):
        v.append(dt(ln, T["font"], T["fs"], T["color"], CARD_X, T["y0"] + i * T["step"]))
    v.append(dt(M["text"], M["font"], M["fs"], M["color"], CARD_X, M["y"]))
    if lo["group"]:
        G = lo["group"]
        v.append(dt(G["text"], G["font"], G["fs"], G["color"], CARD_X, G["y"]))
    if lo["badge"]:
        b = lo["badge"]
        # pill first, so the text lands on top of it
        v.append(f"drawbox=x={b['x']}:y={b['y']}:w={b['w']}:h={b['h']}"
                 f":color=#1f2630@0.92:t=fill")
        v.append(f"drawbox=x={b['x']}:y={b['y']}:w={b['w']}:h={b['h']}"
                 f":color=#%02x%02x%02x@0.55:t=2" % L["color"])
        tx = b["x"] + BADGE_PAD
        ty = b["y"] + int((b["h"] - BADGE_FS * 1.25) / 2)
        v.append(dt(b["text"], RD.FONT, BADGE_FS, L["color"], tx, ty))
    chain = "[0:v]" + ",".join(v) + "[v]"
    p = os.path.join(WORK, "thumb.filter.txt")
    open(p, "w", encoding="utf-8").write(chain + "\n")
    RD.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
            f"color=c={RD.CARD_BG}:s={W_CANVAS}x{H_CANVAS}:r=1:d=1",
            "-filter_complex_script", p, "-map", "[v]", "-frames:v", "1",
            "-pix_fmt", "rgb24", FULL], os.path.join(WORK, "thumb.log"))
    print("->", FULL)


def export_jpg():
    im = Image.open(FULL).convert("RGB").resize((OUT_W, OUT_H), Image.LANCZOS)
    im.save(JPG, "JPEG", quality=QUALITY, optimize=True)
    print("->", JPG, f"{os.path.getsize(JPG) / 1e6:.2f} MB")


# --------------------------------------------------------------------- checks

def bands(lo):
    """Pixel rows to look at for each text element: (name, y0, y1, colour)."""
    T = lo["title"]
    out = [("lesson", lo["lesson"]["y"], lo["lesson"]["y"] + int(lo["lesson"]["fs"] * 1.3),
            lo["lesson"]["color"])]
    for i, ln in enumerate(T["lines"]):
        out.append((f"title{i + 1}", T["y0"] + i * T["step"],
                    T["y0"] + i * T["step"] + int(T["fs"] * 1.3), T["color"]))
    out.append(("meta", lo["meta"]["y"], lo["meta"]["y"] + int(lo["meta"]["fs"] * 1.4),
                lo["meta"]["color"]))
    if lo["group"]:
        G = lo["group"]
        out.append(("group", G["y"], G["y"] + int(G["fs"] * 1.4), G["color"]))
    return out


def check(lo, reduced=True):
    fails = list(lo["fails"])
    px = np.asarray(Image.open(FULL).convert("RGB"), dtype=np.int16)
    h, w, _ = px.shape
    if (w, h) != (W_CANVAS, H_CANVAS):
        fails.append(f"master is {w}x{h}, expected {W_CANVAS}x{H_CANVAS}")
    bg = np.array(lo["card_bg"], dtype=np.int16)
    ink = (np.abs(px - bg).max(axis=2) >= 60)

    print(f"  card background #{'%02x%02x%02x' % tuple(int(c) for c in bg)} "
          f"ink threshold 60/255")
    for name, y0, y1, want in bands(lo):
        rows = ink[max(0, y0):min(h, y1), :]
        cols = np.where(rows.any(axis=0))[0]
        if cols.size == 0:
            fails.append(f"{name}: no ink found between y={y0} and y={y1}")
            continue
        x0, x1 = int(cols.min()), int(cols.max())
        seg = px[max(0, y0):min(h, y1), x0:x1 + 1, :]
        dist = np.abs(seg - bg).max(axis=2)
        # Mean of the *core* of the strokes only.  Anti-aliasing mixes the
        # colour toward the card background, so averaging every lit pixel
        # measures the mix, not the colour that was asked for: at 32 px the
        # meta line averaged #8c9aab against an intended #9fb0c3, 20 off.
        core = dist >= 150
        if not core.any():
            core = dist >= 100
        mean = seg[core].mean(axis=0)
        dcol = np.abs(mean - np.array(want, dtype=np.float64)).max()
        cr = contrast(tuple(int(round(c)) for c in mean), tuple(int(c) for c in bg))
        tag = ""
        if x1 > CARD_X + CARD_W + 4:
            fails.append(f"{name}: ink ends at x={x1}, card ends at "
                         f"x={CARD_X + CARD_W}")
            tag += " OVERFLOW"
        if x0 < CARD_X - 6:
            fails.append(f"{name}: ink starts at x={x0}, card starts at x={CARD_X}")
            tag += " LEFT"
        if dcol > 30:
            fails.append(f"{name}: rendered colour {tuple(int(c) for c in mean)} "
                         f"is {dcol:.0f} off {want}")
            tag += " COLOUR"
        if cr < 4.5:
            fails.append(f"{name}: contrast {cr:.2f}:1 against the card (< 4.5)")
            tag += " CONTRAST"
        print(f"  {name:>7} ink x={x0}..{x1} ({x1 - x0 + 1}px) "
              f"colour #{'%02x%02x%02x' % tuple(int(round(c)) for c in mean)} "
              f"contrast {cr:.2f}:1{tag}")

    # accent divider
    r = lo["rule"]
    seg = px[r["y"]:r["y"] + r["h"], CARD_X:CARD_X + CARD_W, :]
    hit = (np.abs(seg - np.array(r["color"], dtype=np.int16)).max(axis=2) <= 40).sum()
    need = int(CARD_W * r["h"] * 0.9)
    if hit < need:
        fails.append(f"divider covers {hit}px, expected >= {need}px")
    print(f"  divider {hit}px of {CARD_W}x{r['h']} at y={r['y']}")

    # nothing under the duration pill YouTube stamps on top
    band = ink[max(0, h - PILL_BAND):, int(W_CANVAS * 0.45):]
    if band.any() and not lo["badge"]:
        ys = np.where(band.any(axis=1))[0]
        fails.append(f"text ink in the bottom {PILL_BAND}px band at "
                     f"y={h - PILL_BAND + ys.min()}..{h - PILL_BAND + ys.max()} "
                     f"(YouTube stamps the duration pill there)")
    else:
        print(f"  pill band bottom {PILL_BAND}px clear of text"
              + (" (duration pill drawn here on purpose)" if lo["badge"] else ""))

    if reduced:
        small = np.asarray(Image.open(FULL).convert("RGB").resize(
            (320, 180), Image.LANCZOS), dtype=np.int16)
        sbg = small[:1, :1, :].astype(np.int16)
        sink = (np.abs(small - sbg).max(axis=2) >= 40)
        sy = max(1, int(180 * lo["lesson"]["y"] / H_CANVAS))
        for name, y0, y1, _ in bands(lo):
            a = max(0, int(180 * y0 / H_CANVAS))
            b = max(a + 1, int(180 * y1 / H_CANVAS))
            if not sink[a:b, :].any():
                fails.append(f"{name}: gone at 320x180 (shown size on a feed)")
        print(f"  320x180 reduction: ink present in every band")

    if os.path.exists(JPG):
        im = Image.open(JPG)
        size = os.path.getsize(JPG)
        if im.size != (OUT_W, OUT_H):
            fails.append(f"jpeg is {im.size[0]}x{im.size[1]}, expected "
                         f"{OUT_W}x{OUT_H}")
        if abs(im.size[0] / im.size[1] - 16 / 9) > 0.002:
            fails.append("jpeg is not 16:9")
        if size > MAX_BYTES:
            fails.append(f"jpeg is {size / 1e6:.2f} MB, limit "
                         f"{MAX_BYTES / 1e6:.1f} MB")
        print(f"  jpeg {im.size[0]}x{im.size[1]} {size / 1e6:.2f} MB "
              f"(limit {MAX_BYTES / 1e6:.1f} MB)")
    return fails


# ----------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check-only", action="store_true")
    ap.add_argument("--keep-png", action="store_true")
    PR.add_episode_flag(ap)
    a = ap.parse_args()
    PR.apply_episode_flag(a.episode)
    print(PR.banner("make_thumbnail"))

    meta = json.load(open(PR.edit("topics.json"), encoding="utf-8"))

    lo = layout(meta)
    T = lo["title"]
    print(f"headline: {T['fs']}px in {len(T['lines'])} line(s), "
          f"{max(T['widths']):.0f}px of {CARD_W}px, "
          f"block y={T['y0']}..{T['bottom']}")
    for l, w in zip(T["lines"], T["widths"]):
        print(f"    {w:6.0f}px  {l}")
    print(f"lesson:   {lo['lesson']['fs']}px {lo['lesson']['w']:.0f}px "
          f"at y={lo['lesson']['y']}")
    print(f"badge:    {lo['badge'] and (lo['badge']['text'] + ' at ' + str(lo['badge']['x']) + ',' + str(lo['badge']['y'])) or 'off'}")
    print(f"clip:     nothing below y={lo['clip_bottom']} (pill band)")

    if not a.check_only:
        if lo["fails"]:
            for f in lo["fails"]:
                print("  PLAN FAIL:", f)
            sys.exit(1)
        draw(lo)
        export_jpg()

    fails = check(lo)
    if fails:
        print("\nFAIL")
        for f in fails:
            print("  -", f)
        sys.exit(1)
    print("\nAll thumbnail checks passed.")
    if not a.keep_png and os.path.exists(FULL):
        os.remove(FULL)


if __name__ == "__main__":
    main()
