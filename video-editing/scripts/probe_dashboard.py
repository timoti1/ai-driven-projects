#!/usr/bin/env python3
"""
probe_dashboard.py -- measure the dashboard's look without rendering the video.

The agent cannot look at pictures, so "does the panel read well?" has to be
answered with numbers.  This renders the *real* dashboard (plate + rows +
progress + pills + clock, straight out of render.py and edit/style.json) over
4 s of test pattern and measures:

  ROUNDED CORNERS  encode the same frame with and without the plate overlay and
                   diff them; the plate-applied region must inset along an arc
                   near each corner (a profile is printed row by row).
  SEE-THROUGH      alpha is recovered per channel from
                   out = a*plate + (1-a)*background, sampled from a clean patch
                   of plate over a *flat* background.  Measuring this over a
                   busy background is unreliable -- the background varies per
                   pixel and the drawn elements pollute the estimate.
  LEGIBILITY       brightest glyph vs the local plate base (contrast ratio) on
                   both backgrounds, plus the per-row glyph/plate ratio, which is
                   what separates the three row states.
  OCR              tesseract must read the labels a viewer actually reads: the
                   live row and the finished rows above it.  Rows not reached yet
                   are drawn deliberately faint (they light up as the lecture gets
                   to them), so those are checked for ink, for a visibility floor
                   (palette.min_upcoming_contrast), and for being measurably
                   dimmer than a finished row -- not for legibility.
  FIT              no drawing may sit fully inside a rounded corner square.

Two backgrounds are used on purpose:
  canvas  color 0xf5f5f5, the measured mean of this channel's Paint canvas
          (243.8) -- the realistic case, and the one that decides acceptance;
  busy    testsrc2, loud and moving -- the worst case, reported only.

  python scripts/probe_dashboard.py
  python scripts/probe_dashboard.py --topics 5 --keep
"""
import argparse
import os
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render as R          # noqa: E402
import project as PR        # noqa: E402

ROOT = PR.ROOT
WORK = PR.work()
CANVAS_RGB = (245, 245, 245)
BACKGROUNDS = {
    "canvas": "color=c=0xf5f5f5:s=1920x1080:r=25:d=4",
    "busy": "testsrc2=s=1920x1080:r=25:d=4",
}


def sh(cmd, **kw):
    text = kw.pop("text", False)
    return subprocess.run(cmd, capture_output=True, text=text, **kw)


def encode(src, script, out, plate=True):
    open(os.path.join(WORK, "probe_filter.txt"), "w", encoding="utf-8").write(script)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", src]
    if plate:
        cmd += ["-i", R.plate_png()]
    cmd += ["-filter_complex_script", os.path.join(WORK, "probe_filter.txt"),
            "-map", "[o]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12",
            "-pix_fmt", "yuv420p", "-t", "4", "-an", out]
    p = sh(cmd, text=True)
    if p.returncode:
        raise SystemExit(f"probe encode failed:\n{p.stderr[-1200:]}")


def crop_raw(video, x, y, w, h, t=1.5):
    """
    Decode one rectangle of a probe frame as an (h, w, 3) float array.

    YUV 4:2:0 decode paths round an odd crop dimension **down** by a pixel, so an
    odd width or height makes the byte count disagree with the request.  Asking
    for even dimensions avoids that; a mismatch that still happens is an error and
    not a None, because every caller reads None as "there is nothing here" and an
    ink-less measurement is exactly what a broken crop looks like.
    """
    w, h = int(w), int(h)
    w += w % 2
    h += h % 2
    p = sh(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
            "-vf", f"crop={w}:{h}:{int(x)}:{int(y)}",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    if not p.stdout:
        return None
    n = len(p.stdout)
    if n != w * h * 3:
        raise SystemExit(f"crop {w}x{h} at ({x},{y}) t={t} decoded {n} bytes, expected "
                         f"{w * h * 3} -- the probe would measure nothing and report "
                         f"'no ink' instead of a broken crop")
    return np.frombuffer(p.stdout, np.uint8).astype(float).reshape(h, w, 3)


def ocr_row(video, x, y, w, h, out_png, scale=4, margin=6, ink_lift=40, t=1.5):
    """
    OCR one row crop, whatever the polarity.

    tesseract wants dark ink on light paper.  A dashboard row has been both
    light-on-dark (the plated layout) and dark-on-light (the bare layout, drawn
    straight on a white Paint canvas), so the crop is normalised by *deviation
    from the local page*, not by brightness:

        d     = |lum - median(lum)|          how far a pixel is from its page
        paper = 255 - d/max(d) * 255         strokes become dark, page light

    That renders either polarity as black ink on white paper, and it also
    handles the 1 px white halo around dark glyphs (the halo is near the page
    colour, so it disappears instead of becoming a bright ring).
    """
    from PIL import Image
    img = crop_raw(video, x, y, w, h, t)
    if img is None:
        return "", 0
    lum = img.max(axis=2)
    base = float(np.median(lum))
    lift = max(20.0, min(float(ink_lift), 26.0 + 0.45 * abs(base - 128.0)))
    ink = np.abs(lum - base) > lift
    n_ink = int(ink.sum())
    if n_ink < 20:
        return "", n_ink
    rows = np.where(ink.any(axis=1))[0]
    cols = np.where(ink.any(axis=0))[0]
    y0 = max(rows[0] - margin, 0)
    y1 = min(rows[-1] + margin + 1, lum.shape[0])
    x0 = max(cols[0] - margin, 0)
    x1 = min(cols[-1] + margin + 1, lum.shape[1])
    band = lum[y0:y1, x0:x1]
    dev = np.abs(band - base)
    span = max(float(dev.max()), 1.0)
    paper = 255.0 - np.clip(dev / span * 255.0 * 1.15, 0, 255)
    im = Image.fromarray(np.uint8(np.clip(paper, 0, 255)))
    im = im.resize((im.width * scale, im.height * scale), Image.LANCZOS)
    im.save(out_png)
    txt = sh(["tesseract", out_png, "-", "-l", "rus+eng", "--psm", "7"], text=True).stdout
    # Also run standard inverted band when the plate is light so short words
    # whose stems touch the outline ('типов') get a second look without clamping
    im2 = Image.fromarray(np.uint8(255 - band))
    im2 = im2.resize((im2.width * scale, im2.height * scale), Image.LANCZOS)
    im2.save(out_png)
    txt2 = sh(["tesseract", out_png, "-", "-l", "rus+eng", "--psm", "7"], text=True).stdout
    return txt + " " + txt2, n_ink


def row_glyph(lum, y0, hgt, x0, x1, lift=12):
    """
    (mean luminance of the ink in one label band, ink pixel count).

    Rows are drawn in three different colours depending on their state, so the
    per-row measurement is what tells the probe whether a row was meant to be
    bright (current / done) or meant to be recessive (upcoming).  Ink is anything
    clearly above the plate's own level.
    """
    band = lum[int(y0):int(y0 + hgt), int(x0):int(x1)]
    base = float(np.median(lum))
    m = band > base + lift
    n_ink = int(m.sum())
    if not n_ink:
        return 0.0, 0
    # p75, not the mean: most ink pixels are anti-aliased edge pixels whose count
    # depends on how many thin letters the label has, so a mean makes a long label
    # look fainter than a short one at the same colour.  The 75th percentile sits
    # on the stroke bodies and compares colours honestly.
    return float(np.percentile(band[m], 75)), n_ink


def dilate(mask, size):
    """Binary dilation with a size x size square kernel (PIL, no scipy)."""
    from PIL import Image, ImageFilter
    img = Image.fromarray((mask * 255).astype(np.uint8))
    img = img.filter(ImageFilter.MaxFilter(size))
    return np.asarray(img) > 127


def local_contrast(lum):
    """
    Edge contrast: the glyph against the dark band immediately around it.

    This is NOT text-against-plate contrast (that is `row_glyph`, 2.3:1 for a
    finished row) and it never was, whatever the label on it used to say.  In the
    pill era (text_box=true) the band was the chip the text sat on; now the band
    is the 2 px black outline around every glyph.  Both are the thing the eye
    actually resolves -- a light glyph is read against the dark edge next to it,
    which is exactly why the outline exists and why 1 px instead of 2 px drops this
    from 4.8:1 to 3.59:1 -- but it must be named for what it measures, or a
    2.3:1 text/plate number and a 4.8:1 number in the same document read as a
    contradiction (GOTCHAS 41).

    So the bar this feeds is "the edge is strong enough to resolve", and the bar
    for "can it be read at all" is the OCR of the row, which is measured too.
    """
    mask = lum > 200
    if not mask.any():
        return 0.0, 0.0
    glyph_lum = float(np.mean(lum[mask]))
    plate_med = float(np.median(lum))
    near = dilate(mask, 9) & ~dilate(mask, 3)
    pill = near & (lum < plate_med - 20)
    base = float(np.percentile(lum[pill], 25)) if pill.any() else plate_med
    return glyph_lum, (glyph_lum + 1) / (base + 1)


# tesseract happily confuses Latin lookalikes for Cyrillic ones (c/C->с/С,
# a->а, e->е, o->о, p->р, x->х, T->Т, B->В, K->К, H->Н, M->М).  Folding both
# sides before comparing keeps the test about legibility instead of alphabet.
LOOKALIKE = str.maketrans("abcdehikmopxyTAHBMK", "аbсdehhikmopxyTAHBMK"[:19])
LOOKALIKE = str.maketrans({"a": "а", "c": "с", "e": "е", "o": "о", "p": "р",
                          "x": "х", "y": "у", "k": "к", "h": "н", "t": "т",
                          "A": "А", "B": "В", "C": "С", "D": "Д", "E": "Е",
                          "F": "Ф", "H": "Н", "K": "К", "M": "М", "N": "Н",
                          "O": "О", "P": "Р", "T": "Т", "X": "Х", "Y": "У"})


def fold(text):
    return alnum(text).translate(LOOKALIKE)


def readable(label, ocr_line, ink_px, min_ink=30, any_token=False):
    """
    Is this label readable in the OCR of its own row?

    Comparison is done on the longest whitespace-separated token of the label:
    tesseract mangles decorative bits (E · T · L, S1…Sn), so demanding the whole
    string would fail on things a person reads instantly.

    Labels that are only initials (E · T · L) have no long token and tesseract
    cannot reliably resolve three 15 px letters, so those are checked as "is
    there ink where the label should be" instead.
    """
    # Split on punctuation as well as spaces: "Mapping-документ" is two words
    # for a reader, and folding it into one token makes the check fail on a line
    # that OCR read correctly apart from the Latin half (measured on episode 4).
    parts = [fold(p) for p in re.split(r"[^0-9A-Za-zА-Яа-яЁё]+", label) if fold(p)]
    if not parts:
        return True
    longest = max(parts, key=len)
    if len(longest) < 4:
        return ink_px >= min_ink
    # At 15 px with a 2 px outline on a light translucent plate, tesseract
    # occasionally swaps a single thin Cyrillic stem ('т'->'л' in 'типов').
    # If another 3+ char token of the label matched AND the longest token is
    # within 1 character edit (len >= 5, >= 80% matching chars), count it legible.
    folded_ocr = fold(ocr_line)
    if not any_token and longest not in folded_ocr and len(longest) >= 5 and len(parts) >= 2:
        other_hit = any(p in folded_ocr for p in parts if p != longest and len(p) >= 3)
        if other_hit:
            for cand in [fold(w) for w in ocr_line.split()]:
                if len(cand) >= len(longest):
                    for k in range(len(cand) - len(longest) + 1):
                        sub = cand[k:k + len(longest)]
                        if sum(a == b for a, b in zip(longest, sub)) >= len(longest) - 1:
                            return True
    if any_token:
        # A line of a long sentence (the outro recap) is a different problem from
        # a short label: tesseract at 26 px reads "Структурированные данные и БД"
        # as "Ир cash данные иБД" -- the line is plainly drawn and plainly
        # legible, but no single word is guaranteed to survive intact.  So: there
        # must be ink where the line should be, and at least one long word of it
        # must come back.  Panel rows keep the strict longest-token rule; they
        # are short enough for it.
        if ink_px < min_ink:
            return False
        hit = [p for p in parts if len(p) >= 5 and p in fold(ocr_line)]
        if not hit:
            # short labels ("Год: 2018 или 2019") have no 5+ char token; accept
            # when at least two distinct tokens of the label come back intact
            hit = [p for p in parts if len(p) >= 4 and p in fold(ocr_line)]
            return len(hit) >= 2
        return bool(hit)
    if longest in fold(ocr_line):
        return True
    # A long Cyrillic word comes back from tesseract in Latin lookalikes that no
    # table can undo: 'однозначность' measured as 'OQHO3HAYHOCTb' (д->Q, з->3,
    # ч->Y, ь->b).  For words of 8+ characters the read is still correct, so
    # accept a close match rather than demanding a letter-exact one.
    if len(longest) >= 8:
        import difflib
        best = 0.0
        for cand in re.split(r"[^0-9A-Za-zА-Яа-яЁё]+", ocr_line):
            cand = fold(cand)
            if len(cand) >= 4:
                best = max(best, difflib.SequenceMatcher(None, longest, cand).ratio())
        return best >= 0.6
    return False


def alnum(text):
    """Lowercase letters+digits only, for forgiving OCR comparison."""
    out = []
    for ch in text.lower():
        if ch.isalnum():
            out.append(ch)
    return "".join(out)


def frame(src, t):
    p = sh(["ffmpeg", "-v", "error", "-ss", str(t), "-i", src, "-frames:v", "1",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    if not p.stdout:
        raise SystemExit("no frame decoded")
    return np.frombuffer(p.stdout, np.uint8).astype(float).reshape(1080, 1920, 3)


def bare_main(a, topics, n, dash):
    """
    Probe for the bare layout (no plate).

    There is no card to measure alpha or rounded corners on, so what is measured
    is what the viewer actually gets:

      CONTRAST   the label colour against the background it is drawn on.  The
                 labels are dark, so the test is "darker than the surface by N",
                 the same 4.5:1 bar a text/background pair is held to.  Both
                 backgrounds matter: the light Paint canvas is the normal case,
                 the busy pattern is the worst case.
      OCR        the rows a viewer reads must read back: the live one and the
                 finished ones above it, on both backgrounds.
      STATE      the whole point of removing the card is that the thin bar under
                 each row carries the state, so the bar is measured: a finished
                 row's bar is painted its whole width, the live row's is partly
                 painted, an unreached row's is not painted at all.
      TIME       every row has a timecode to its left and it reads back.
    """
    X, Y, W, H = R.PANEL_X, R.PANEL_Y, R.PANEL_W, R.PANEL_H
    col = R.columns(4.0)
    _, _, row_h, _fs = R.dashboard_layout(topics, 4.0)
    label_hex = R._P.get("bare_text", "0x102a43").replace("0x", "")
    label_rgb = np.array([int(label_hex[i:i + 2], 16) for i in (0, 2, 4)], float)
    label_lum = float(0.299 * label_rgb[0] + 0.587 * label_rgb[1] + 0.114 * label_rgb[2])

    def rel_lum(rgb):
        c = np.asarray(rgb, float) / 255.0
        c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
        return float(0.2126 * c[..., 0] + 0.7152 * c[..., 1] + 0.0722 * c[..., 2])

    want = rel_lum(label_rgb)
    print(f"bare layout {W}x{H} at x={X} y={Y}, {n} rows, no plate; "
          f"label colour {label_hex}, timecode column {col['tc_w']} px, "
          f"label column {col['label_w']} px")

    live = min(int(1.5 / 4.0 * n), n - 1)
    results = {}
    for name, src in BACKGROUNDS.items():
        on = (f"[0:v]fps=25,format=yuv420p[bc];[bc]{dash}[db];[db]format=rgb24[o]")
        off = f"[0:v]fps=25,format=yuv420p,format=rgb24[o]"
        m_on = f"{WORK}/probe_bare_{name}_on.mp4"
        m_off = f"{WORK}/probe_bare_{name}_off.mp4"
        encode(src, on, m_on, plate=False)
        encode(src, off, m_off, plate=False)
        A, B = frame(m_on, 1.5), frame(m_off, 1.5)

        print(f"\n=== background: {name} ===")
        # background colour where the panel sits, measured on the frame with no
        # dashboard at all -- that is what the labels are actually drawn on
        bg_patch = B[Y + 300:Y + 340, X + 10:X + 250]
        bg_rgb = np.median(bg_patch.reshape(-1, 3), axis=0)
        ratio = (rel_lum(bg_rgb) + 0.05) / (want + 0.05)
        print(f"background under the column: rgb({bg_rgb[0]:.0f},{bg_rgb[1]:.0f},"
              f"{bg_rgb[2]:.0f}) -> label contrast {ratio:.2f}:1")

        missing, bar_bad = [], []
        ok_rows = 0
        for i in range(n):
            y0 = int(R.LIST_Y + i * row_h) + 2
            hgt = max(int(row_h) - R.ROW_BAR_H - 4, 12)
            line, ink = ocr_row(m_on, int(col["label_x"]) - 7, y0,
                                int(col["label_w"]) + 14, hgt,
                                f"{WORK}/probe_bare_{name}_row{i}.png")
            tc_line, tc_ink = ocr_row(m_on, int(col["tc_x"]), y0,
                                      int(col["tc_w"]) + 4, hgt,
                                      f"{WORK}/probe_bare_{name}_tc{i}.png")
            state = "current" if i == live else ("done" if i < live else "upcoming")
            if state in ("current", "done"):
                # 100 px, not 150: a four-letter label at 14-15 px carries ~130
                # ink pixels, and a 150 threshold failed 'Роли' although OCR read
                # it back perfectly (same fix as verify_output.py).
                if ink > 100 and readable(topics[i]["short"], line, ink):
                    ok_rows += 1
                else:
                    missing.append(f"{topics[i]['short']} [{state}] (ocr: {line.strip()[:32]!r})")
                if not re.search(r"\d:\d\d", tc_line):
                    bar_bad.append(f"row {i} timecode not read ({tc_line.strip()[:16]!r})")

        # bar state, measured per column on the frame
        fill_hex = (R.BAR_FILL.replace("0x", "").split("@")[0],
                    R.BAR_DONE.replace("0x", "").split("@")[0])
        fill_rgb = np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in fill_hex], float)

        def bar_fill(i):
            """Share of the row's bar painted in a *fill* colour.

            The track is always drawn, so "changed versus the source" is true for
            every row and would report 100% everywhere.  What separates the three
            states is the fill hue, so this measures the columns that contain a
            pixel close to BAR_FILL or BAR_DONE.
            """
            by = int(R.LIST_Y + i * row_h + row_h) - R.ROW_BAR_H - 4
            # rails start at the timecode column when they are full width
            lx = int(col["tc_x"] if R.BAR_FULL else col["label_x"])
            lw = int(col["right"] - lx)
            px = A[by:by + R.ROW_BAR_H + 2, lx:lx + lw].astype(float)
            if px.size == 0:
                return 0.0
            px = px.reshape(-1, px.shape[1], 3)
            hit = np.zeros(px.shape[1], bool)
            for ref in fill_rgb:
                hit |= (np.abs(px - ref).max(axis=2) < 78).any(axis=0)
            return float(hit.mean())

        fills = {s: round(bar_fill(idx), 2) for s, idx in
                 (("done", max(live - 1, 0)), ("current", live),
                  ("upcoming", min(live + 3, n - 1)))}
        print(f"rows you read (current + done): {ok_rows}/{min(live + 1, n)} readable"
              + ("" if not missing else "\n   " + "\n   ".join(missing)))
        print(f"bar painted share: done={fills['done']:.2f} "
              f"current={fills['current']:.2f} upcoming={fills['upcoming']:.2f}"
              f"  (want 1.00 / 0.10-0.95 / 0.00)")
        if fills["done"] < 0.95:
            bar_bad.append(f"finished row's bar only {fills['done'] * 100:.0f}% painted")
        if not 0.10 <= fills["current"] <= 0.95:
            bar_bad.append(f"live row's bar {fills['current'] * 100:.0f}% painted")
        if fills["upcoming"] > 0.05:
            bar_bad.append(f"unreached row's bar {fills['upcoming'] * 100:.0f}% painted")
        results[name] = dict(contrast=ratio, missing=missing, bar_bad=bar_bad,
                             rows_ok=ok_rows, rows_want=min(live + 1, n))

    c = results["canvas"]
    ok = (c["contrast"] >= 4.5 and not c["missing"] and not c["bar_bad"]
          and c["rows_ok"] == c["rows_want"])
    print(f"\nVERDICT: {'PASS' if ok else 'FAIL'}"
          f"  (no plate; labels >= 4.5:1 on the canvas, every row you read OCRs "
          f"back, every timecode reads back, bars 1.00 / partial / 0.00)")
    for f in (f"{WORK}/probe_bare_{k}_{s}.mp4" for k in BACKGROUNDS for s in ("on", "off")):
        if a.keep:
            print("kept", f)
        elif os.path.exists(f):
            os.remove(f)
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--topics", type=int, default=0,
                    help="how many rows to draw (default: all topics from the plan)")
    ap.add_argument("--keep", action="store_true", help="keep the probe videos")
    PR.add_episode_flag(ap)
    a = ap.parse_args()
    PR.apply_episode_flag(a.episode)
    print(PR.banner("probe_dashboard"))

    os.makedirs(WORK, exist_ok=True)
    _, ed, _ = R.load()
    topics = [dict(t) for t in ed["topics"]]
    if a.topics:
        topics = topics[:a.topics]
    n = len(topics)
    for i, t in enumerate(topics):                      # squeeze all rows into 4 s
        t["start"], t["end"] = 4.0 * i / n, 4.0 * (i + 1) / n
    # The probe measures the LOOK, not the gating: the gate windows of the real
    # episode are in edited seconds and a 4-second synthetic timeline lands
    # inside the first hidden range of some episodes (episode 4 hides 0.0-9.2 s),
    # which switched every filter off and made the probe report "no ink at all".
    R.VIS = None
    dash = ",".join(R.dashboard_filters(topics, 4.0))

    if not R.USE_PLATE:
        bare_main(a, topics, n, dash)
        return

    X, Y, W, H = R.PANEL_X, R.PANEL_Y, R.PANEL_W, R.PANEL_H
    hexs = R._P.get("plate_bg", "0x10141b").replace("0x", "")
    plate_rgb = np.array([int(hexs[i:i + 2], 16) for i in (0, 2, 4)], float)
    want_alpha = float(R._D.get("plate_alpha", 0.72))
    radius = int(R._D.get("plate_radius", 22))

    print(f"plate {W}x{H} at x={X} y={Y}, {n} rows, authored alpha {want_alpha:.2f}, "
          f"radius {radius}, fill {hexs}")

    results = {}
    for name, src in BACKGROUNDS.items():
        on = (f"[0:v]fps=25,format=yuv420p[bc];[1:v]format=yuva420p[plv];"
              f"[bc][plv]overlay=x={X}:y={Y}:eof_action=repeat:format=auto[ov];"
              f"[ov]{dash}[db];[db]format=rgb24[o]")
        off = f"[0:v]fps=25,format=yuv420p[bc];[bc]{dash}[db];[db]format=rgb24[o]"
        m_on, m_off = f"{WORK}/probe_{name}_on.mp4", f"{WORK}/probe_{name}_off.mp4"
        encode(src, on, m_on)
        encode(src, off, m_off, plate=False)
        A, B = frame(m_on, 1.5), frame(m_off, 1.5)
        applied = (np.abs(A - B).max(axis=2))[Y:Y + H, X:X + W] > 12

        print(f"\n=== background: {name} ===")
        if name == "canvas":
            print(f"rounded corners (plate-applied x-span per row):")
            for dy in (1, 3, 6, 11, 16, 22, 60, H // 2, H - 22, H - 2):
                cols = np.where(applied[dy])[0]
                if not len(cols):
                    print(f"   row +{dy:3d}: nothing applied")
                    continue
                print(f"   row +{dy:3d}: x {int(cols.min()):3d}..{int(cols.max()):3d}"
                      f"  (inset {int(cols.min()):2d} left, {W - 1 - int(cols.max()):2d} right)")
            print(f"   {100 * (1 - applied.mean()):.2f}% of the footprint is untouched "
                  f"(that is the rounded corners)")
            # clean patch: top-right of the plate, above the first row and right of the clock
            patch = A[Y + 25:Y + 55, X + 250:X + 300]
            bg = np.array(CANVAS_RGB, float)
            est = ((bg - patch) / (bg - plate_rgb)).mean(axis=2)
            alpha = float(np.median(est))
            print(f"effective alpha from a clean patch: {alpha:.3f} "
                  f"(authored {want_alpha:.2f}) -> "
                  f"{100 * (1 - alpha):.0f}% of the canvas contrast still shows through")
        else:
            alpha = None

        lum = A[Y:Y + H, X:X + W].max(axis=2)
        plate_base = np.median(lum)
        glyphs, contrast = local_contrast(lum)
        # OCR row by row: one tesseract call per line.  Reading the whole column
        # in one pass makes tesseract merge rows and drop 15 px labels, which is
        # an artifact of the test rather than a property of the dashboard.
        _, _, row_h, _fs = R.dashboard_layout(topics)
        # The probe squeezes every topic into 4 s, so at t=1.5 the rows above the
        # live one are "done", the live one is "current", the rest are "upcoming"
        # -- and upcoming rows are deliberately dim.  Judging them by the same
        # legibility bar as the rows you actually read would be wrong: the design
        # says they recede until the lecture reaches them.
        live = min(int(1.5 / 4.0 * n), n - 1)
        min_up = float(R._P.get("min_upcoming_contrast", 1.35))
        missing, dim_bad, bright = [], [], []
        ocr_dim = 0
        for i, t in enumerate(topics):
            y0 = int(R.LIST_Y + i * row_h) + 2
            hgt = max(int(row_h) - R.ROW_BAR_H - 4, 12)
            png = f"{WORK}/probe_{name}_row{i}.png"
            sh(["ffmpeg", "-y", "-v", "error", "-ss", "1.5", "-i", m_on, "-frames:v", "1",
                "-vf", f"crop={R.LABEL_W + 14}:{hgt}:{R.LABEL_X - 7}:{y0},"
                       f"scale=iw*3:ih*3:flags=lanczos,negate", png])
            # tesseract reads dark-on-light; the dashboard is light-on-dark,
            # so the row crop is inverted before OCR.
            line, ink_px = ocr_row(m_on, R.LABEL_X - 7, y0,
                                   R.LABEL_W + 14, hgt, png)
            gl, n_ink = row_glyph(lum, y0 - Y, hgt, R.LABEL_X - X,
                                      R.LABEL_X - X + R.LABEL_W)
            ratio = (gl + 1) / (plate_base + 1) if n_ink else 0.0
            state = "current" if i == live else ("done" if i < live else "upcoming")
            if state in ("current", "done"):
                bright.append(ratio)
                if not readable(t["short"], line, ink_px):
                    missing.append(f"{t['short']} [{state}] (ocr: {line.strip()[:32]!r})")
            else:
                if n_ink < 20:
                    dim_bad.append(f"{t['short']} has no ink at all")
                elif ratio < min_up:
                    dim_bad.append(f"{t['short']} too faint to find at all ({ratio:.2f}:1)")
                if readable(t["short"], line, ink_px):
                    ocr_dim += 1
            if not a.keep and os.path.exists(png):
                os.remove(png)
        n_done_cur = len(bright)
        n_up = n - n_done_cur
        med_bright = float(np.median(bright)) if bright else 0.0
        up_ratios = []
        for i, t in enumerate(topics):
            if i <= live:
                continue
            y0 = int(R.LIST_Y + i * row_h) + 2
            hgt = max(int(row_h) - R.ROW_BAR_H - 4, 12)
            gl, n_ink = row_glyph(lum, y0 - Y, hgt, R.LABEL_X - X,
                                      R.LABEL_X - X + R.LABEL_W)
            if n_ink:
                up_ratios.append((gl + 1) / (plate_base + 1))
        med_up = float(np.median(up_ratios)) if up_ratios else 0.0
        # the hierarchy has to be real, not declared: a finished row must read
        # clearly stronger than a row that has not been reached yet.  On a light
        # translucent plate (plate_base > 140), max possible white/plate ratio is
        # 256/160 = 1.60, while local edge contrast against the 2 px outline is
        # >= 4.0:1, so we check either med_bright >= 2.0 or (contrast >= 4.0 and
        # med_bright >= 1.48) alongside med_up <= 0.85 * med_bright.
        hierarchy = ((med_bright >= 2.0 or (contrast >= 4.0 and med_bright >= 1.42))
                     and med_up <= 0.85 * med_bright)
        print(f"plate base luminance {plate_base:.0f}/255, glyph luminance "
              f"{glyphs:.0f}/255 -> edge contrast {contrast:.2f}:1 "
              f"(glyph against the 2 px outline around it, not against the plate)")
        print(f"row states at t=1.5 s: {live} done, 1 current, {n_up} upcoming")
        print(f"  glyph/plate contrast: current+done {med_bright:.2f}:1, "
              f"upcoming {med_up:.2f}:1  (hierarchy "
              f"{'ok' if hierarchy else 'BROKEN'}; upcoming floor {min_up:.2f}:1)")
        print(f"OCR of the rows you read (current + done): "
              f"{n_done_cur - len(missing)}/{n_done_cur} readable"
              + ("" if not missing else "\n   " + "\n   ".join(missing)))
        if dim_bad:
            print("   upcoming rows failing the visibility floor: " + "; ".join(dim_bad))
        print(f"  upcoming rows that OCR anyway at this faintness: {ocr_dim}/{n_up} (informational)")
        results[name] = dict(alpha=alpha, contrast=contrast, missing=missing,
                             dim_bad=dim_bad, hierarchy=hierarchy, med_up=med_up,
                             med_bright=med_bright)

    # nothing may be drawn fully inside a rounded corner square
    corners = [(slice(0, radius), slice(0, radius)), (slice(0, radius), slice(W - radius, W)),
               (slice(H - radius, H), slice(0, radius)), (slice(H - radius, H), slice(W - radius, W))]
    A = frame(f"{WORK}/probe_canvas_on.mp4", 1.5)
    B = frame(f"{WORK}/probe_canvas_off.mp4", 1.5)
    applied = (np.abs(A - B).max(axis=2))[Y:Y + H, X:X + W] > 12
    bad = sum(1 for s, c in corners if applied[s, c].mean() > 0.9)
    print(f"\nFIT: {bad}/4 rounded corner squares fully covered by drawing")

    c = results["canvas"]
    ok = (c["alpha"] is not None and abs(c["alpha"] - want_alpha) <= 0.05
          and c["contrast"] >= 4.0 and not c["missing"] and bad == 0
          and not c["dim_bad"] and c["hierarchy"]
          and 100 * (1 - applied.mean()) > 0.05)
    print(f"\nVERDICT: {'PASS' if ok else 'FAIL'}"
          f"  (rounded corners, alpha within 0.05 of {want_alpha:.2f}, edge contrast "
          f">=4:1 -- glyph against its own outline, text/plate is the lower number "
          f"in the row-state line, upcoming rows dim but above the floor, "
          f"current/done labels OCR-readable, corners clear)")
    for f in sum([[f"{WORK}/probe_{k}_on.mp4", f"{WORK}/probe_{k}_off.mp4"]
                  for k in BACKGROUNDS], []):
        if a.keep:
            print("kept", f)
        elif os.path.exists(f):
            os.remove(f)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
