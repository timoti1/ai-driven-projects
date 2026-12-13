#!/usr/bin/env python3
"""
render.py -- build the ffmpeg graph and render the edited video.

  A) render/audio_cut.wav                (scripts/cut_audio.py, sample-exact)
  B) cuts + dashboard + audio cleanup -> render/content.mp4   (one encode)
  C) intro.mp4 / outro.mp4                                   (two short cards)
  D) concat demuxer, stream copy      -> render/final.mp4     (lossless join)

Why a single long encode: every extra full-length pass softens screen text.
The intro/outro joins are dip-to-black (fade out / fade in), so the assembly
needs no re-encode.

Why the audio is cut outside ffmpeg: aselect drops a whole 1024-sample audio
block whenever a cut falls inside it, which measured ~40 ms per cut and would
have run the narration 16 s early by the end. See scripts/cut_audio.py.

Text metrics come from PIL, so a title that is too wide for the canvas is
measured and wrapped or shrunk instead of silently running off the edge -- the
intro headline was 2356 px wide on a 1680 px card and lost half of its text.

  --test N   render only the first N seconds (fast visual check)
  --only     subset of: content,intro,outro,concat
"""
import argparse, json, math, os, subprocess, sys

try:
    from PIL import ImageFont
except ImportError:                                  # fit checks degrade to guesses
    ImageFont = None

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project as PR                                              # noqa: E402

# Root = the repo (shared code, fonts, style.json).  EP = one episode's folder
# (edit/, source/, work/, render/, logs/), so re-cutting one episode never
# touches another's files.  Which episode: $VIDPROJ_EPISODE or episode.txt.
ROOT = PR.ROOT
EP = PR.EP
R = PR.render()
os.makedirs(R, exist_ok=True)

# House style lives in style.json so the next video keeps the same look.
# Every key is optional; the values below are the defaults.  An episode may
# override single keys in episodes/<name>/edit/style.json (see project.py).
def _load_style():
    return PR.load_style()


_S = _load_style()
_P = _S.get("palette", {})
_D = _S.get("dashboard", {})
_C = _S.get("cards", {})
_T = _S.get("transitions", {})
_E = _S.get("encode", {})
_A = _S.get("audio", {})
_F = _S.get("fonts", {})

def _font(key, default):
    """
    Resolve a font path from style.json, failing loudly when it is missing.

    A relative path is taken from the project root, so a cloned tree finds its own
    fonts/ directory; an absolute path (a system font) still works.  A missing
    font has to stop the run here: ffmpeg either falls back to another face or
    dies inside a 20 minute encode, and neither tells you which key was wrong.
    """
    p = _F.get(key, default)
    if not os.path.isabs(p):
        p = os.path.join(ROOT, p)
    if not os.path.exists(p):
        raise SystemExit(f"style.json fonts.{key} points at a file that does not "
                         f"exist: {p}\n  put the font in fonts/ or set the key to a "
                         f"system path (fc-list | grep -i <name>)")
    return p


FONT = _font("bold", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
FONT_R = _font("regular", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
# Slanted cut for the credit line's URL.  Manrope ships no italics upstream, so
# this is derived from the regular by scripts/make_italic_font.py; the DejaVu
# oblique is only a fallback for a tree whose derived font has not been built.
FONT_I = _font("italic", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf")
# Fixed-width face for the timecode column.  A proportional font makes the
# column ragged (a '1' is narrower than a '0'), which is exactly what the
# lecturer asked to fix; a monospace face plus zero padding gives an identical
# string width for every row, so the digits line up in a true column.
FONT_MONO = _font("mono", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf")
# The timer is the header cell of the timecode column: same face as the times
# below it, one weight heavier, in the clock blue.
FONT_MONO_B = _font("mono_bold", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf")
# The list heading ("ТЕМЫ ВЫПУСКА") is set in the family's boldest cut: at 13-14 px
# the semibold reads as body text and disappears above a column of labels.
FONT_HEAD = _font("heading", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
# Full-width rails: the header rule and the per-row bars start at the timecode
# column, not at the label column, so every underline in the panel is one length.
BAR_FULL = bool(_D.get("bar_full_width", True))
# Left inset of the bare column.  With the rails running full width, the
# timecode column sat 4 px from the panel's left edge and read as glued to the
# frame; the whole column is nudged right by this much.
COL_INSET = int(_D.get("column_inset", 16))

# Sapphire RX 9070 (ROCm0/HIP0, PCI 06:00.0 -> card1 -> renderD128). The
# Gigabyte card (renderD129) is normally busy serving models, so the edit
# encode is pinned to the Sapphire render node.
VAAPI_DEVICE = _E.get("vaapi_device", "/dev/dri/renderD128")
VA_CODEC = _E.get("codec", "h264_vaapi")
VA_QP = _E.get("global_quality", 20)
GOP = _E.get("gop", 50)
EXTRA_HW = _E.get("extra_hw_frames", 16)

W_CANVAS = _S.get("canvas", {}).get("width", 1920)
H_CANVAS = _S.get("canvas", {}).get("height", 1080)
FPS = _S.get("canvas", {}).get("fps", 25)

# Dashboard geometry: one narrow column down the right edge of the frame.
# On this recording Paint's canvas stops short of the screen edge, so x>=1600
# below the ribbon is empty grey canvas margin and hides nothing when covered.
# (Not for the whole lecture -- see panel_gates.py and edit/panel_gates.json.)
PANEL_X = _D.get("panel_x", 1600)
PANEL_W = _D.get("panel_w", 320)
PANEL_Y = _D.get("panel_y", 112)
PANEL_H = _D.get("panel_h", 896)
LIST_Y = _D.get("list_y", 186)
ROW_H_WANT = _D.get("row_h", 34)
ROW_FS_WANT = _D.get("row_fontsize", 15)
TICK_FS = _D.get("tick_fontsize", 17)
# Manrope has no U+2713, so the tick comes from a font that does; the glyph is
# a real character in the filter file (an earlier version passed the literal
# string \u2713, which drawtext printed as six ASCII characters).
TICK_FONT = _font("tick", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
TICK_GLYPH = _D.get("tick_glyph", "\u2713")
MARKER_DOT = int(_D.get("marker_dot", 7))
ROW_H_MAX = float(_D.get("row_h_max", 44))
# Smallest row that still reads: the label needs its own height plus 8 px of
# air above the progress bar, and 11 px is the floor fit_fs will go to.
ROW_H_MIN = float(_D.get("row_h_min", 22))
ROW_CLEAR = int(_D.get("row_bottom_clear", 16))
CLOCK_FS = _D.get("clock_fontsize", 26)
CLOCK_TOTAL_FS = int(_D.get("clock_total_fontsize", 18))
CLOCK_GAP = int(_D.get("clock_gap", 12))
# Total episode length next to the running clock.  Off by default: the header is
# a timer, and two clock-shaped numbers side by side read as one value.
SHOW_TOTAL = bool(_D.get("show_total", False))
HEAD_FS = int(_D.get("list_header_fontsize", _D.get("header_fontsize", 13)))

# Where the clock/heading block sits.  The hairline under it is baked into the
# plate PNG (make_plate.py), so its position is defined once here in plate-local
# coordinates and make_plate.py imports it -- two files computing the same line
# independently is how the rule and the text end up 6 px apart.
# The hairline always sits a fixed 10 px above the first row, and the heading and
# the timer sit on the line above it.  It used to be capped by a term computed
# from the clock's size, so moving `list_y` moved the rows but left the heading
# behind (the gap under the rule grew and the two drifted apart).
RULE_Y = LIST_Y - PANEL_Y - 10
CLOCK_Y = PANEL_Y + 16
HEAD_Y = PANEL_Y + RULE_Y - 6 - HEAD_FS
if RULE_Y < HEAD_FS + 16:
    raise SystemExit(
        f"style.json dashboard: list_y={LIST_Y} leaves only {RULE_Y} px above the "
        f"list for the heading ({HEAD_FS} px) and the plate's top inset -- raise "
        f"list_y by at least {HEAD_FS + 16 - RULE_Y} px")
LIST_HEAD = _D.get("list_header", "ТЕМЫ ВЫПУСКА")
ROW_BAR_H = _D.get("row_bar_h", 3)
STEPS = _D.get("progress_steps", 8)
# The bare layout reveals its bar in finer steps: the bar spans the whole label
# column, so 8 steps would jump 30 px at a time.
STEPS_BARE = max(int(_D.get("progress_steps", 12)), 8)
GLOB_STEPS = _D.get("global_steps", 40)
GLOB_W = _D.get("global_bar_w", 4)

# The plate (rounded, translucent, see scripts/make_plate.py) replaces the old
# flat drawbox panel.  Its rounded outline is inset by plate_border_w, so the
# progress rail and the row highlight are inset a little too and never cross a
# corner arc.
# plate_png is stored relative to the episode (each episode has its own plate),
# unlike fonts.*, which are relative to the repo because the fonts are shared.
PLATE = (_D.get("plate_png", "render/panel_plate.png")
         if os.path.isabs(_D.get("plate_png", ""))
         else os.path.join(EP, _D.get("plate_png", "render/panel_plate.png")))
# Bare layout: no grey card behind the list.  The topic column is drawn straight
# on the video as "timecode | label | thin progress bar", so the lecture stays
# visible and the panel stops reading as one big grey rectangle.
USE_PLATE = bool(_D.get("plate", True))
# The side column can be switched off entirely: the table of contents is then a
# card between the intro and the lecture ("contents" in cards.*).  When it is
# off, content() adds no dashboard filters at all -- the body is the lecture
# with the pauses cut, nothing more.
DASH_ON = bool(_D.get("enabled", True))
RAIL_INSET = _D.get("rail_inset", 4)
RAIL_X = PANEL_X + RAIL_INSET
RAIL_Y = PANEL_Y + RAIL_INSET * 2
RAIL_H = PANEL_H - RAIL_INSET * 4
TICK_X = RAIL_X + GLOB_W + 8

# Bare layout: a timecode column on the left of every row.
TC_ON = bool(_D.get("timecode", True))
TC_FS = int(_D.get("timecode_fontsize", 15))
TC_GAP = int(_D.get("timecode_gap", 18))
# Zero-pad the hour field ("0:04:16" -> "00:04:16"), so every timecode is the
# same number of characters and the column has no ragged edge.
TC_PAD = bool(_D.get("timecode_pad_hours", True))
# Width is measured from the widest timecode this episode can print, so the
# column never has to move when a topic crosses 1 hour (GOTCHAS 51).
TC_W = 0.0
LABEL_X = PANEL_X + RAIL_INSET
LABEL_W = PANEL_X + PANEL_W - RAIL_INSET - LABEL_X
# Thin dark outline on every dashboard glyph: keeps text crisp while the
# plate itself stays see-through (measured: 3.32:1 without it, 4.5:1+ with).
TEXT_BORDER_W = int(_D.get("text_border_w", 1))
TEXT_BORDER_COLOR = _D.get("text_border_color", "0x000000@0.55")
TEXT_EDGE = f"borderw={TEXT_BORDER_W}:bordercolor={TEXT_BORDER_COLOR}"
# Per-label dark boxes ("pills") were measured to be what made rows readable
# over a white Paint canvas, and they are still available -- but they made the
# panel read as a stack of buttons rather than a table of contents, so the
# default is off and legibility comes from the plate colour plus the 1 px
# outline.  probe_dashboard.py re-measures contrast on every style change; if
# rows ever drop below 4:1 again, set text_box back to true.
TEXT_BOX_COLOR = _D.get("text_box_color", "0x000000@0.42")
TEXT_BOX_PAD = int(_D.get("text_box_borderw", 5))
TEXT_BOX = (f"box=1:boxcolor={TEXT_BOX_COLOR}:boxborderw={TEXT_BOX_PAD}"
            if _D.get("text_box", False) else "")

ACCENT = _P.get("accent", "0x39c6ff")
ACCENT2 = _P.get("accent_done", "0x7ee787")
TRACK = _P.get("track", "0x23272f")
PANEL_BG = f"{_P.get('panel_bg', '0x10141b')}@{_P.get('panel_alpha', '0.80')}"
# Bare layout colours.  One label colour for every row, by request: a dark slate
# that measures ~12.9:1 on the light Paint canvas, with a 1 px white halo so it
# stays resolvable where the video behind it is dark (probe_dashboard.py checks
# both backgrounds).
TXT_BARE = _P.get("bare_text", "0x102a43")
BAR_TRACK = _P.get("bare_bar_track", "0x7c8b9c@0.55")
BAR_FILL = _P.get("bare_bar_fill", "0x0b63c4")
BAR_DONE = _P.get("bare_bar_done", "0x0f7b3f")
TXT_MAIN = _P.get("text_primary", "white")
# Hierarchy is carried by brightness: upcoming 0xc4cfd9 < done 0xe8eef5
# < current white+bold.  Upcoming used to be 0x8b97a7, which measured only
# 3.6:1 against its own pill -- fine for a human glance, too faint for OCR
# at 15 px, and 15 of 23 rows are "upcoming" at any moment.
TXT_CHIP = _P.get("text_done", _P.get("text_secondary", "0xdfe6ee"))
# Plated layout only: `text_upcoming` was removed from the palette when the bare
# layout landed (one colour for every label), so the fallback has to be a real
# value rather than a missing key.
TXT_MUTE = _P.get("text_upcoming", "0x8a95a2")
TXT_CARD = _P.get("text_card_body", "0xcfd8e3")
TXT_META = _P.get("text_card_meta", "0x9fb0c3")
CARD_BG = _P.get("card_bg", "0x0b0f16")

INTRO_DUR = _C.get("intro_dur", 7.0)
# Contents card, shown between the intro and the lecture: the same background,
# the same accent rule and the same faces as the two cards around it, listing
# every topic with its edited timestamp.  The dashboard column is gone from the
# lecture itself (`dashboard.enabled: false`), so this card is the only place a
# viewer sees the table of contents.
CONTENTS_DUR = _C.get("contents_dur", 7.0)
CONTENTS_HEADING = _C.get("contents_heading", "Что разбираем в этом выпуске")
CONTENTS_BOTTOM = _C.get("contents_bottom", 1000)
CONTENTS_FS_MAX = _C.get("contents_fontsize", 24)
CONTENTS_TC_GAP = _C.get("contents_tc_gap", 18)
OUTRO_DUR = _C.get("outro_dur", 10.0)
CARD_X = _C.get("card_x", 120)
CARD_W = W_CANVAS - 2 * CARD_X
RECAP_X = _C.get("recap_x", 150)
RECAP_Y0 = _C.get("recap_y0", 300)
RECAP_FS = _C.get("recap_fontsize", 26)
# Which topics the outro card lists is a `"recap": true` flag on the topic in
# edit/topics.json -- see outro_layout().  It used to be an index list here, and
# an index list shifts silently when a topic is added or removed.
RECAP_BOTTOM = _C.get("recap_bottom", 940)
# Line pitch is a multiple of the font size, so shrinking the font to fit
# the card shrinks the spacing with it.
RECAP_LINE_MULT = _C.get("recap_line_mult", 1.45)

FADE_C_IN = _T.get("content_fade_in", 0.5)
FADE_C_OUT = _T.get("content_fade_out", 1.2)


# ---------------------------------------------------------------- text metrics

_FONTS = {}


def pil_font(path, size):
    if (path, size) not in _FONTS:
        _FONTS[(path, size)] = ImageFont.truetype(path, size)
    return _FONTS[(path, size)]


def text_w(s, path, size):
    """Rendered width of s in px. Without PIL this is a conservative guess."""
    if ImageFont is None:
        return len(s) * size * 0.62
    return pil_font(path, size).getlength(s)


def ascent(path, size):
    """Baseline offset above the drawtext y for this font at this size."""
    return pil_font(path, int(size)).getmetrics()[0]


def fit_fs(texts, path, max_w, want, floor=11):
    """Largest fontsize <= want at which every string fits max_w."""
    for fs in range(int(want), floor - 1, -1):
        if max(text_w(t, path, fs) for t in texts) <= max_w:
            return fs
    return floor


def wrap(s, path, size, max_w, max_lines=2):
    """Greedy word wrap; ellipsises instead of ever running off the card."""
    words, lines, cur = s.split(), [], ""
    for wd in words:
        cand = wd if not cur else cur + " " + wd
        if text_w(cand, path, size) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and text_w(last + "…", path, size) > max_w:
            last = last[:-1]
        lines[-1] = last.rstrip(" ,") + "…"
    return lines


# ------------------------------------------------------------------- ffmpeg io

def esc(s):
    """Escape a literal string for ffmpeg drawtext text='...'.

    drawtext expands %{...} and rejects any other '%' ("Stray %"), which drops
    the whole drawtext line -- episode 12 lost the "%python, %java" contents row
    this way.  There is no escape that renders a literal '%', so titles must
    avoid it; warn instead of failing silently.
    """
    if "%" in s:
        print(f"WARNING: drawtext cannot render '%' in {s!r}; row will be dropped")
    s = s.replace("\\", "\\\\").replace(":", "\\:").replace(",", "\\,")
    s = s.replace("'", "\u2019").replace(";", "\\;").replace("%", "\\%")
    return s


def fmt_tc(t, pad=None):
    """
    H:MM:SS, or 00:MM:SS for the topic column.

    Two callers, two needs:

    * the row timecodes are a *column*, so they are zero-padded to a constant
      width (`timecode_pad_hours`, on by default) and set in a monospace face
      (`fonts.mono`).  Without both, the left edge of the column is ragged:
      '0:04:16' and '0:10:08' differ by a character.
    * the running clock in the header stays unpadded: '0:13:56' is the time
      elapsed, not a table cell.
    """
    if pad is None:
        pad = False
    t = int(round(t))
    h, m, sec = t // 3600, t % 3600 // 60, t % 60
    return (f"{h:02d}:{m:02d}:{sec:02d}" if pad else f"{h}:{m:02d}:{sec:02d}")


# Each ':' in a drawtext text is read as an option separator unless escaped,
# and the timecode is built from eif expansions, so both the expression and the
# literal colon have to survive two layers of escaping.
#
# TC_EXPR_PAD is the header cell of the timecode column: hour field zero-padded
# ("00:00:20"), so it is exactly as wide as "00:04:16" on the rows below it.
# TC_EXPR is the plated layout's clock, which keeps the compact "0:13:56".
TC_EXPR_PAD = ("%{eif\\:trunc(t/3600)\\:d\\:2}\\:%"
               "{eif\\:trunc(mod(t\\,3600)/60)\\:d\\:2}\\:%"
               "{eif\\:trunc(mod(t\\,60))\\:d\\:2}")
TC_EXPR = ("%{eif\\:trunc(t/3600)\\:d}\\:%"
           "{eif\\:trunc(mod(t\\,3600)/60)\\:d\\:2}\\:%"
           "{eif\\:trunc(mod(t\\,60))\\:d\\:2}")


def load():
    cuts = json.load(open(PR.edit("cuts.json"), encoding="utf-8"))
    top = json.load(open(PR.edit("topics_edited.json"), encoding="utf-8"))
    meta = json.load(open(PR.edit("topics.json"), encoding="utf-8"))
    return cuts, top, meta


def visibility_expr():
    """
    Time ranges (edited seconds) during which the dashboard may be drawn.

    edit/panel_gates.json comes from scripts/panel_gates.py, which measures
    how much of the right column the lecturer actually uses.  Without this the
    panel sits on top of a browser window the lecturer opens around 14:40 for
    several minutes.  Returning None means "always draw".
    """
    p = PR.edit("panel_gates.json")
    if not os.path.exists(p):
        return None
    g = json.load(open(p, encoding="utf-8"))
    vis = g.get("visible") or []
    if not vis:
        return None
    if len(vis) == 1 and vis[0][0] <= 0.01 and vis[0][1] >= g.get("edited_duration", 1e9):
        return None
    return "+".join(f"between(t,{s:.3f},{e:.3f})" for s, e in vis)


VIS = visibility_expr()


def gate(expr):
    """AND a per-frame condition with the dashboard's visibility windows."""
    if expr is None:
        # No gates at all (no panel_gates.json, or the probe measuring the look
        # on a synthetic timeline) means "always": an empty string here would
        # leave `enable=''` and ffmpeg rejects the whole graph.
        return f"enable='{VIS}'" if VIS is not None else "enable='1'"
    if VIS is None:
        return f"enable='{expr}'"
    return f"enable='({expr})*({VIS})'"


def cut_filter(kept):
    """
    One streaming select filter holding every kept interval (video only).

    Two traps this formulation avoids:

    1. memory. The obvious [0:v]trim=...:end=... per interval followed by
       concat=n=414 makes ffmpeg auto-insert a `split` with 414 outputs, which
       decodes far ahead and buffers a frame per branch: 12.7 GB RSS and an
       OOM kill on a 104-minute 1080p lecture. select evaluates a per-frame
       predicate on one stream, so memory stays flat (~330 MB).

    2. retiming. setpts=PTS-STARTPTS only *shifts* timestamps by the first
       kept frame's PTS; the gaps between kept intervals stay in the timeline,
       and the following fps=25 fills every gap with duplicated frames. It
       looked fine and came out the full uncut length (6575 s instead of
       6238 s). Frames must be *renumbered*: setpts=N/FRAME_RATE/TB compacts
       the timeline so its length equals the sum of the kept ranges.

    3. boundary arithmetic. between(t,A,B) compares a double derived from the
       frame's rational PTS against a decimal constant, with no tolerance.
       Between two values that are mathematically equal, ffmpeg's rounding and
       the rounding of the parsed constant can disagree, and the frame exactly
       at the boundary is silently dropped: 52 of 155 964 frames went missing
       across 414 ranges, which is a lip-sync error that grows to 2.1 s by the
       end of the film -- invisible in the container duration, because the
       *audio* track is exactly the planned length and the muxer reports the
       longer stream.  between(n,A,B) on frame indices has no rounding at all,
       and it is exact because build_plan.py snaps every cut to the frame grid
       and the source is CFR (assert_cfr below).
    """
    expr = "+".join(f"between(n,{int(round(s * FPS))},{int(round(e * FPS)) - 1})"
                    for s, e in kept)
    # Deliverable is always 1920x1080: the cards, the panel geometry and every
    # number in style.json are authored in that frame.  A source recorded at
    # 720p (episode 5 is 1280x720 -- YouTube has no 1080p for it) is scaled up
    # once, here, so the panel and the cards are drawn at 1:1 and the series
    # keeps one frame size.  A source that is already 1080p gets no scale node.
    up = ""
    sw, sh = source_size()
    if (sw, sh) != (W_CANVAS, H_CANVAS):
        up = f",scale={W_CANVAS}:{H_CANVAS}:flags=lanczos"
        print(f"source is {sw}x{sh}: scaling to {W_CANVAS}x{H_CANVAS} in the cut "
              f"filter (one resize, before the dashboard is drawn)")
    return [f"[0:v]select='{expr}',setpts=N/FRAME_RATE/TB,"
            f"fps={FPS}{up},format=yuv420p,setsar=1[bc]"]


_SRC_SIZE = {}


def source_size():
    """(width, height) of the source video, probed once per run."""
    if not _SRC_SIZE:
        src = source_file(json.load(open(PR.edit("topics.json"), encoding="utf-8")))
        p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                            "-show_entries", "stream=width,height",
                            "-print_format", "json", src],
                           capture_output=True, text=True)
        st = json.loads(p.stdout)["streams"][0]
        _SRC_SIZE["wh"] = (int(st["width"]), int(st["height"]))
    return _SRC_SIZE["wh"]


def assert_cfr(meta):
    """
    n-based selection is only correct if the source really is one constant
    frame rate with the first frame at PTS 0.  Check it with ffprobe instead of
    assuming it from the container; a variable-rate screen recording would make
    frame indices disagree with seconds.
    """
    src = source_file(meta)
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=nb_frames,duration,start_pts,"
                        "avg_frame_rate,r_frame_rate,time_base",
                        "-print_format", "json", src],
                       capture_output=True, text=True)
    st = json.loads(p.stdout)["streams"][0]
    nbf = int(st["nb_frames"])
    dur = float(st["duration"])
    ok = (st["r_frame_rate"] == f"{FPS}/1" and st["avg_frame_rate"] == f"{FPS}/1"
          and int(st["start_pts"]) == 0 and nbf == round(dur * FPS))
    if not ok:
        raise SystemExit(
            f"source is not CFR {FPS} from PTS 0 "
            f"(nb_frames={nbf}, duration={dur}, r={st['r_frame_rate']}, "
            f"avg={st['avg_frame_rate']}, start_pts={st['start_pts']}); "
            "frame-number selection would drift against seconds")
    print(f"source CFR check: {nbf} frames = {dur:.2f}s at {FPS} fps, start_pts 0")


def audio_filter(total, chain=None):
    """Filter chain for the pre-cut WAV, whose length is already exact."""
    if chain is None:
        chain = (f"highpass=f={_A.get('highpass', 70)},"
                 f"afftdn=nr={_A.get('denoise_nr', 11)}:nf={_A.get('denoise_nf', -32)},"
                 f"dynaudnorm=f={_A.get('dynaudnorm_f', 250)}:g={_A.get('dynaudnorm_g', 13)}"
                 f":p={_A.get('dynaudnorm_p', 0.45)}:m={_A.get('dynaudnorm_m', 2)},"
                 f"alimiter=limit={_A.get('limiter', 0.95)},"
                 f"afade=t=in:st=0:d=0.6,"
                 f"afade=t=out:st={max(total - 1.4, 0):.3f}:d=1.4")
    return [f"[1:a]{chain}[aout]"]


# ------------------------------------------------------------------- dashboard

# drawbox evaluates x/y/w/h once at filter init: `t` is not available there,
# so an animated width silently falls back to "full width". Progress is drawn
# as a few step segments gated by `enable`, which *is* evaluated per frame.
def columns(total):
    """
    X positions and widths of the panel's columns for this episode.

    With `dashboard.timecode` on (the bare layout), each row is
    `timecode | label | bar`:

        tc_x .. tc_x+tc_w      right-aligned timecode of the topic start
        label_x .. label_x+label_w   the topic label, and its bar underneath

    The timecode column is measured from the widest string this episode will
    print (the last topic's start time), so it does not shift when a topic
    crosses the hour mark.  With timecode off the label simply starts at the
    left inset, which is how the plated layout worked.
    """
    left = PANEL_X + (COL_INSET if not USE_PLATE else RAIL_INSET)
    right = PANEL_X + PANEL_W - RAIL_INSET
    tc_w = 0
    if TC_ON:
        tc_w = int(math.ceil(text_w(fmt_tc(total, TC_PAD), FONT_MONO, TC_FS))) + 2
    label_x = left + (tc_w + TC_GAP if TC_ON else 0)
    return {"tc_x": left, "tc_w": tc_w, "label_x": label_x,
            "label_w": right - label_x, "right": right}


def clock_box(total):
    """
    Where the elapsed clock is drawn, as (x, y, w, h) in frame pixels.

    One function for two callers, so the checker measures the pixels the
    renderer actually painted: bare layout puts the timer at the head of the
    timecode column at the list heading's size; the plated layout keeps the old
    26 px clock above the labels.
    """
    col = columns(total)
    if USE_PLATE:
        return col["label_x"], CLOCK_Y, col["label_w"], CLOCK_FS + 6
    fs = min(TC_FS, dashboard_layout_fs(total))
    # Width is the timecode column, not the whole header line: the heading sits
    # on the same baseline, and a crop that includes it makes tesseract read
    # "00:10:30 ТЕМЫ ВЫПУСКА" as one string.
    w = (col["tc_w"] + 4) if TC_ON else 220
    return (col["tc_x"] if TC_ON else col["label_x"]), HEAD_Y, w, fs + 6


def dashboard_layout_fs(total):
    """Label font size for this episode (the timecode never exceeds it)."""
    tops_path = PR.edit("topics_edited.json")
    try:
        tops = json.load(open(tops_path, encoding="utf-8"))["topics"]
    except (OSError, KeyError):
        return TC_FS
    return dashboard_layout(tops, total)[3]


def dashboard_layout(topics, total=None):
    """Row height and label size that actually fit the plate.

    With few topics the leftover space is distributed instead of left as a gap
    (rows grow up to row_h_max).  With many topics the rows have to shrink: the
    old formula only ever grew them, so a long lecture drew its rows past the
    bottom of the plate and off the frame -- 25 topics at 34 px need 850 px of
    the ~790 the plate has.  Shrinking is bounded by ROW_H_MIN, and a lecture
    that needs more rows than that fails here instead of rendering an overflow.
    """
    if total is None:
        total = 0.0
    col = columns(total)
    fs = fit_fs([t["short"] for t in topics], FONT, col["label_w"], ROW_FS_WANT)
    # rows must stop short of the plate's rounded bottom corner
    room = (PANEL_Y + PANEL_H) - LIST_Y - max(RAIL_INSET * 2, ROW_CLEAR)
    n = max(len(topics), 1)
    row_h = min(max(ROW_H_WANT, room / n), ROW_H_MAX)
    if room / n < ROW_H_WANT:
        row_h = room / n
        if row_h < ROW_H_MIN:
            raise SystemExit(
                f"{n} topics do not fit the panel: {room:.0f} px available, "
                f"{ROW_H_MIN:.0f} px is the smallest readable row "
                f"({room / n:.1f} px would be needed). Merge topics into fewer "
                f"rows (see edit/topics.json/_granularity) or grow dashboard."
                f"panel_h in style.json.")
    # keep the row text clear of its own progress bar
    fs = min(fs, int((row_h - ROW_BAR_H - 8) / 1.16))
    if row_h < ROW_H_WANT or fs < ROW_FS_WANT:
        print(f"dashboard: {len(topics)} topics -> row_h={row_h:.1f} "
              f"fontsize={fs} (wanted {ROW_H_WANT}/{ROW_FS_WANT})")
    return col["label_x"], col["label_w"], row_h, max(fs, 9)


def dashboard_filters(topics, total):
    """All dashboard filters.

    Two layouts live here:

    * plated (`dashboard.plate: true`) -- the old card: an overlaid RGBA PNG with
      rounded corners, a left progress rail, a tick or dot per row.  Kept because
      a future episode may be recorded over a busy slide deck where text needs a
      backdrop.
    * bare (`dashboard.plate: false`, the default) -- no card at all.  Each row is
      `timecode | label | thin bar`, one label colour for every row, and the thin
      bar under each label is the progress: empty until the topic starts, filling
      while it plays, full once it is over.  This is the layout the lecturer asked
      for after seeing the grey card: the card was a big grey rectangle that took
      attention away from the drawing, while the bars carry the same information
      in 2 px.
    """
    f = []
    col = columns(total)
    label_x, label_w, row_h, fs = dashboard_layout(topics, total)
    # The timecode never grows past the label size: an episode whose labels had
    # to shrink (episode 1: 22 rows at 13 px) must not end up with timecodes
    # bigger than the topics they belong to.
    tc_fs = min(TC_FS, fs)

    # --- clock and heading -------------------------------------------------
    if USE_PLATE:
        txt_edge = TEXT_EDGE
        head_col = TXT_CHIP
    else:
        txt_edge = f"borderw={TEXT_BORDER_W}:bordercolor={_P.get('bare_halo', '0xffffff@0.42')}"
        head_col = TXT_BARE

    if USE_PLATE:
        # overall progress rail down the plate's left edge
        f.append(f"drawbox=x={RAIL_X}:y={RAIL_Y}:w={GLOB_W}:h={RAIL_H}"
                 f":color={TRACK}@0.9:t=fill:" + gate(None))
        seg = RAIL_H / GLOB_STEPS
        for k in range(1, GLOB_STEPS + 1):
            f.append(f"drawbox=x={RAIL_X}:y={RAIL_Y + seg * (k - 1):.1f}"
                     f":w={GLOB_W}:h={seg + 0.6:.2f}:color={ACCENT}@0.9:t=fill"
                     ":" + gate(f"gte(t,{total * k / GLOB_STEPS:.3f})"))

    clock_y, head_y = CLOCK_Y, HEAD_Y
    # Only the elapsed clock is drawn.  The total duration used to sit next to
    # it ("0:13:56 | 2:19:25"); a viewer does not need the episode length in
    # every frame, and the two numbers together read as one confusing value.
    # `dashboard.show_total: true` brings it back (it is the plated layout's
    # header, and the check in verify_output.py follows the same key).
    clock_col = ACCENT if USE_PLATE else _P.get("bare_clock", "0x0b5aa8")
    if USE_PLATE:
        f.append(f"drawtext=fontfile={FONT}:text='{TC_EXPR}'"
                 f":fontcolor={clock_col}:fontsize={CLOCK_FS}:x={label_x}:y={clock_y}"
                 f":{txt_edge}:" + gate(None))
    else:
        # The timer is the header *of the timecode column*: same baseline, same
        # size and same bold cut as "ТЕМЫ ВЫПУСКА", only in the clock blue.  A
        # 26 px clock above 14 px headings read as a separate object floating
        # over the list (and it pushed the heading off its row).
        # Right-aligned on the same column as the rows, using the widest value
        # the clock's own format can print: bold mono has the same advance width
        # as regular mono, so a left-aligned timer sat those 3 px left of the
        # times below it and never lined up.
        clk_ref = fmt_tc(total, TC_PAD)
        clk_x = ((col['tc_x'] + col['tc_w']
                  - text_w(clk_ref, FONT_MONO_B, tc_fs)) if TC_ON else label_x)
        f.append(f"drawtext=fontfile={FONT_MONO_B}:text='{TC_EXPR_PAD}'"
                 f":fontcolor={clock_col}:fontsize={tc_fs}"
                 f":x={clk_x:.0f}:y={head_y}"
                 f":{txt_edge}:" + gate(None))
    if SHOW_TOTAL:
        total_tc = fmt_tc(total)
        div_x = label_x + text_w(total_tc, FONT, CLOCK_FS) + 8
        f.append(f"drawbox=x={div_x}:y={clock_y + 3}:w=1:h={CLOCK_FS - 6}"
                 f":color={head_col}@0.55:t=fill:" + gate(None))
        f.append(f"drawtext=fontfile={FONT_R}:fontcolor={head_col}:fontsize={CLOCK_TOTAL_FS}"
                 f":text='{esc(total_tc)}':x={div_x + CLOCK_GAP}"
                 f":y={clock_y + ascent(FONT, CLOCK_FS) - ascent(FONT_R, CLOCK_TOTAL_FS)}"
                 f":{txt_edge}:" + gate(None))
    f.append(f"drawtext=fontfile={FONT_HEAD}:text='{esc(LIST_HEAD)}'"
             f":fontcolor={head_col}:fontsize={HEAD_FS}:x={label_x}"
             f":y={head_y}:{txt_edge}:"
             + gate(None))

    if not USE_PLATE:
        # the hairline the plate used to have baked in, drawn on the video
        f.append(f"drawbox=x={col['tc_x']}:y={PANEL_Y + RULE_Y}"
                 f":w={col['right'] - col['tc_x']}"
                 f":h=1:color={TXT_BARE}@0.55:t=fill:" + gate(None))

    # --- rows --------------------------------------------------------------
    text_h = fs * 1.15
    for i, t in enumerate(topics):
        s, e, y = t["start"], t["end"], LIST_Y + i * row_h
        cur = f"between(t,{s:.3f},{e:.3f})"
        done = f"gte(t,{e:.3f})"
        dur = max(e - s, 0.001)
        ty = y + (row_h - ROW_BAR_H - 4 - text_h) / 2

        if USE_PLATE:
            # dot while it plays, tick once it is over (plated layout only)
            f.append(f"drawbox=x={TICK_X + 2}:y={y + (row_h - MARKER_DOT) / 2:.1f}"
                     f":w={MARKER_DOT}:h={MARKER_DOT}:color={ACCENT}@0.95:t=fill"
                     ":" + gate(cur))
            f.append(f"drawtext=fontfile={TICK_FONT}:text='{esc(TICK_GLYPH)}'"
                     f":fontcolor={ACCENT}:fontsize={TICK_FS}:x={TICK_X}"
                     f":y={y + (row_h - TICK_FS * 1.25) / 2:.1f}:{TEXT_EDGE}:"
                     + gate(done))
            for text, color, font, bdr, g in (
                    (t["short"], TXT_MUTE, FONT_R, f"borderw=1:bordercolor=0x0a1018@0.38", f"lt(t,{s:.3f})"),
                    (t["short"], TXT_MAIN, FONT, TEXT_EDGE, cur),
                    (t["short"], TXT_CHIP, FONT_R, TEXT_EDGE, done)):
                f.append(f"drawtext=fontfile={font}:text='{esc(text)}'"
                         f":fontcolor={color}:fontsize={fs}:x={label_x}"
                         f":y={y + (row_h - ROW_BAR_H - 3 - fs * 1.15) / 2:.1f}:{bdr}:" + gate(g))
        else:
            # Timecode column, right-aligned on the topic's own start time.
            # Two draws, not one: the row that is playing is set bold, and bold
            # in a monospace face keeps the same advance width, so switching
            # weight does not move the column by a pixel.
            if TC_ON:
                tcs = fmt_tc(s, TC_PAD)
                tcx = col['tc_x'] + col['tc_w'] - text_w(tcs, FONT_MONO, tc_fs)
                tcy = ty + (text_h - tc_fs * 1.15) / 2
                f.append(f"drawtext=fontfile={FONT_MONO}:text='{esc(tcs)}'"
                         f":fontcolor={TXT_BARE}:fontsize={tc_fs}"
                         f":x={tcx:.0f}:y={tcy:.1f}:{txt_edge}:"
                         + gate(f"not({cur})"))
                f.append(f"drawtext=fontfile={FONT_MONO_B}:text='{esc(tcs)}'"
                         f":fontcolor={TXT_BARE}:fontsize={tc_fs}"
                         f":x={tcx:.0f}:y={tcy:.1f}:{txt_edge}:" + gate(cur))
            # One colour for every row; the row that is playing is set in the
            # family's bold cut, timecode and label together, and goes back to
            # regular the moment its window closes (the next row picks it up).
            f.append(f"drawtext=fontfile={FONT_R}:text='{esc(t['short'])}'"
                     f":fontcolor={TXT_BARE}:fontsize={fs}:x={label_x}:y={ty:.1f}"
                     f":{txt_edge}:" + gate(f"lt(t,{s:.3f})"))
            f.append(f"drawtext=fontfile={FONT_HEAD}:text='{esc(t['short'])}'"
                     f":fontcolor={TXT_BARE}:fontsize={fs}:x={label_x}:y={ty:.1f}"
                     f":{txt_edge}:" + gate(cur))
            f.append(f"drawtext=fontfile={FONT_R}:text='{esc(t['short'])}'"
                     f":fontcolor={TXT_BARE}:fontsize={fs}:x={label_x}:y={ty:.1f}"
                     f":{txt_edge}:" + gate(done))

        # ---- the thin bar under the row: the whole state model in 2 px ----
        by = y + row_h - ROW_BAR_H - 1
        # The bar spans the label column (not the label's own width): progress has
        # to be read as a fraction of a *consistent* ruler, and a bar that changes
        # length per row makes "half filled" mean a different number of pixels on
        # every line.  Track alpha is low (0.26) so an empty bar reads as a rail,
        # not as a table rule.
        # Rails run the full column width (timecode included) so the header rule
        # and every row's bar are the same length, one under the other.
        bar_w = (col["right"] - col["tc_x"]) if (BAR_FULL and not USE_PLATE) else label_w
        if USE_PLATE:
            f.append(f"drawbox=x={label_x}:y={by:.1f}:w={label_w}:h={ROW_BAR_H}"
                     f":color={TRACK}@0.30:t=fill:" + gate(cur))
            fill_col, steps, gate_prefix = ACCENT, STEPS, cur
        else:
            # track is always there, so an unreached row reads as "empty", not
            # as "no row"; it is deliberately faint
            f.append(f"drawbox=x={col['tc_x'] if BAR_FULL else label_x}:y={by:.1f}"
                     f":w={bar_w:.1f}:h={ROW_BAR_H}"
                     f":color={BAR_TRACK}:t=fill:" + gate(None))
            fill_col, steps, gate_prefix = BAR_FILL, STEPS_BARE, None
        if USE_PLATE:
            psegs = (label_w - 2) / steps
            for k in range(1, steps + 1):
                f.append(f"drawbox=x={label_x + 1 + psegs * (k - 1):.1f}:y={by:.1f}"
                         f":w={psegs + 0.6:.2f}:h={ROW_BAR_H}:color={fill_col}@0.85:t=fill"
                         ":" + gate(f"({gate_prefix})*gte(t,{s + dur * k / steps:.3f})"))
        else:
            # full-width fill, revealed step by step while the topic plays, and
            # drawn as one solid bar once it is over (a finished bar in the
            # 'done' hue, so "all of it" reads as "finished", not "still filling")
            f.append(f"drawbox=x={col['tc_x'] if BAR_FULL else label_x}:y={by:.1f}"
                     f":w={bar_w:.1f}:h={ROW_BAR_H}"
                     f":color={BAR_DONE}:t=fill:" + gate(done))
            psegs = bar_w / steps
            bar_x = col["tc_x"] if BAR_FULL else label_x
            for k in range(1, steps + 1):
                f.append(f"drawbox=x={bar_x:.1f}:y={by:.1f}"
                         f":w={psegs * k + 0.5:.2f}:h={ROW_BAR_H}"
                         f":color={BAR_FILL}:t=fill"
                         ":" + gate(f"({cur})*gte(t,{s + dur * k / steps:.3f})"))
    return f


def run(cmd, log):
    with open(log, "w") as fh:
        p = subprocess.run(cmd, stdout=fh, stderr=subprocess.STDOUT)
    if p.returncode:
        sys.exit(f"ffmpeg failed -> {log}\n" + open(log).read()[-3000:])


def source_file(meta):
    """episodes/<episode>/source/<video_id>.mp4, so a new episode only writes
    its own edit/topics.json and drops the recording in its source/ folder."""
    vid = meta.get("video_id", "")
    for cand in (PR.source(f"{vid}.mp4"), PR.source("input.mp4")):
        if os.path.exists(cand):
            return cand
    sys.exit(f"no source video found for video_id={vid!r} "
             f"(expected {PR.source(f'{vid}.mp4')})")


def audio_wav():
    """render/audio_cut.wav, built on demand from edit/cuts.json."""
    wav = os.path.join(R, "audio_cut.wav")
    cuts = PR.edit("cuts.json")
    if not os.path.exists(wav) or os.path.getmtime(wav) < os.path.getmtime(cuts):
        print("audio_cut.wav is missing or older than cuts.json -- cutting")
        run([sys.executable, os.path.join(ROOT, "scripts/cut_audio.py")],
            PR.log("cut_audio.txt"))
    return wav


def plate_png():
    """render/panel_plate.png, rebuilt whenever the style changes."""
    if not os.path.exists(PLATE) or os.path.getmtime(PLATE) < PR.style_stamp():
        print("panel_plate.png is missing or older than style.json -- drawing")
        run([sys.executable, os.path.join(ROOT, "scripts/make_plate.py")],
            PR.log("make_plate.txt"))
    return PLATE


def content(total_override=0.0, preset="veryfast", vaqp=20):
    cuts, top, meta = load()
    assert_cfr(meta)
    kept, topics, total = cuts["kept"], top["topics"], top["edited_duration"]
    all_topics = [dict(t) for t in topics]
    if total_override:
        kept = [k for k in kept if k[0] < total_override]
        kept[-1] = [kept[-1][0], min(kept[-1][1], total_override)]
        total = sum(e - s for s, e in kept)

    parts = cut_filter(kept)
    # The plate is one static RGBA PNG (plated layout only): overlay repeats it
    # and its rounded alpha silhouette cannot be expressed with drawbox.  One
    # enable expression on the overlay hides the whole plate at once; the text
    # drawn on top is gated by the same windows in gate().  The bare layout has
    # no plate at all, so the content graph gets no extra input and no overlay.
    ov_en = f":enable='{VIS}'" if VIS else ""
    if not DASH_ON:
        # No side column at all: the body is the lecture with the pauses cut.
        parts.append("[bc]null[db]")
    elif USE_PLATE:
        parts.append("[2:v]format=yuva420p[plv]")
        parts.append(f"[bc][plv]overlay=x={PANEL_X}:y={PANEL_Y}"
                     f":eof_action=repeat:format=auto{ov_en}[ov]")
        parts.append("[ov]" + ",".join(
            dashboard_filters(all_topics, top["edited_duration"])) + "[db]")
    else:
        parts.append("[bc]" + ",".join(
            dashboard_filters(all_topics, top["edited_duration"])) + "[db]")
    parts.append(f"[db]fade=t=in:st=0:d={FADE_C_IN},"
                 f"fade=t=out:st={max(total - FADE_C_OUT, 0):.3f}:d={FADE_C_OUT}"
                 f",format=nv12,hwupload[vout]")
    parts += audio_filter(total)

    spath = os.path.join(R, "filter_content.txt")
    open(spath, "w", encoding="utf-8").write("\n;\n".join(parts) + "\n")
    print(f"graph: {len(parts)} chains, {len(kept)} segments, total={total:.1f}s"
          + (f", {VIS.count('between(')} visibility windows" if VIS else ""))

    wav = audio_wav()
    in0 = (["-to", f"{total_override + 2.0:.3f}"] if total_override else []) + ["-i", source_file(meta)]
    in2 = (["-t", f"{total:.3f}"] if total_override else []) + ["-i", wav]
    in_plate = ["-i", plate_png()] if (USE_PLATE and DASH_ON) else []
    out = os.path.join(R, "content_test.mp4" if total_override else "content.mp4")
    run(["ffmpeg", "-y", "-v", "error", "-stats",
         "-extra_hw_frames", str(EXTRA_HW), "-vaapi_device", VAAPI_DEVICE] +
        in0 + in2 + in_plate +
        ["-filter_complex_script", spath,
         "-map", "[vout]", "-map", "[aout]",
         "-c:v", VA_CODEC, "-global_quality", str(vaqp),
         "-pix_fmt", "yuv420p",
         "-g", str(GOP), "-keyint_min", str(FPS),
         "-c:a", "aac", "-b:a", _A.get("bitrate", "160k"),
         "-ar", str(_A.get("sample_rate", 48000)), "-ac", "2",
         "-movflags", "+faststart", out],
        PR.log("render_content.txt"))
    print("->", out)


def card(lines_v, dur, out, tail=""):
    p = os.path.join(R, os.path.basename(out) + ".filter.txt")
    vchain = ("[0:v]" + ",".join(lines_v + ["format=nv12", "hwupload"]) + "[v]")
    achain = (f"[1:a]atrim=0:{dur},asetpts=PTS-STARTPTS,afade=t=in:st=0:d=1.0,"
              f"afade=t=out:st={dur - 1.5}:d=1.5[a]")
    open(p, "w", encoding="utf-8").write("\n;\n".join([vchain, achain]) + "\n")
    run(["ffmpeg", "-y", "-v", "error",
         "-extra_hw_frames", str(EXTRA_HW), "-vaapi_device", VAAPI_DEVICE,
         "-f", "lavfi", "-i",
         f"color=c={CARD_BG}:s={W_CANVAS}x{H_CANVAS}:r={FPS}:d={dur}",
         "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={dur}",
         "-filter_complex_script", p, "-map", "[v]", "-map", "[a]",
         "-c:v", VA_CODEC, "-global_quality", str(VA_QP),
         "-pix_fmt", "yuv420p", "-g", str(GOP), "-keyint_min", str(FPS),
         "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
         "-t", str(dur), "-shortest", out],
        os.path.join(R, os.path.basename(out) + ".log"))
    print("->", out)


def intro(meta):
    """Title card. The headline is measured and wrapped, never clipped."""
    d = INTRO_DUR
    fs = _C.get("title_fontsize", 52)
    while fs > 34 and len(wrap(meta["title"], FONT, fs, CARD_W, 2)) > 2:
        fs -= 2
    lines = wrap(meta["title"], FONT, fs, CARD_W, 2)
    step = int(fs * 1.22)
    y0 = 520
    v = [f"drawtext=fontfile={FONT}:text='{esc(meta['lesson'])}'"
         f":fontcolor={ACCENT}:fontsize={_C.get('lesson_fontsize', 42)}"
         f":x={CARD_X}:y=380",
         f"drawbox=x={CARD_X}:y=470:w={CARD_W}:h=4:color={ACCENT}@0.9:t=fill"]
    for i, ln in enumerate(lines):
        v.append(f"drawtext=fontfile={FONT}:text='{esc(ln)}'"
                 f":fontcolor={TXT_MAIN}:fontsize={fs}:x={CARD_X}:y={y0 + i * step}")
    meta_y = max(720, y0 + len(lines) * step + 30)
    v.append(f"drawtext=fontfile={FONT_R}:text='{esc(meta['channel'])}  ·  "
             f"Data Engineering':fontcolor={TXT_META}"
             f":fontsize={_C.get('meta_fontsize', 30)}:x={CARD_X}:y={meta_y}")
    v.append("fade=t=in:st=0:d=%.1f,fade=t=out:st=%.1f:d=%.1f"
             % (_T.get("intro_fade_in", 0.8), d - _T.get("intro_fade_out", 0.9),
                _T.get("intro_fade_out", 0.9)))
    print(f"intro: headline {fs}px in {len(lines)} line(s), "
          f"{max(text_w(l, FONT, fs) for l in lines):.0f}px of {CARD_W}px")
    card(v, d, os.path.join(R, "intro.mp4"))


def outro_layout(tops):
    """Which topics the outro card lists, at what size, at which y.

    Selection is the topic's own `"recap": true` flag (edit/topics.json), not an
    index list in style.json: when episode 1 lost a topic, its `recap_pick`
    [1,5,8,11,13,19,22] silently fell out of range and the card drew 6 of 7
    lines.  A flag cannot point at the wrong topic; at worst it is missing, and
    that is an error rather than a slightly shorter card.

    Returns (picks, fontsize, [y per line]); verify_output.py measures the same
    list, so the card it checks is the card that gets drawn.
    """
    picks = [t for t in tops if t.get("recap")]
    if not picks:
        raise SystemExit('no topic is marked "recap": true in edit/topics.json '
                         "-- the outro card would be empty")
    fs = RECAP_FS
    while fs > 18 and RECAP_Y0 + len(picks) * int(fs * RECAP_LINE_MULT) > RECAP_BOTTOM:
        fs -= 1
    ys = [RECAP_Y0 + k * int(fs * RECAP_LINE_MULT) for k in range(len(picks))]
    return picks, fs, ys


def outro_footer():
    """
    The credit line at the bottom of the outro card: how the episode was made and
    where the pipeline lives.

    Returns a dict of the drawn line, or None when neither cards.footer_text nor
    cards.footer_url is set:

        {fontsize, y, gap, width, segments: [{text, font, color, x, w}, ...]}

    Two segments, on purpose.  One drawtext call is one font and one colour, and a
    credit line in which the URL is the same face and colour as the words around it
    is one grey smear nobody parses -- the link is the actionable part, so it gets
    its own shape and hue: the prefix stays roman grey, the URL slanted and blue.
    ffmpeg cannot do that in one call, so the line is composed from pieces laid out
    at measured x offsets.

    The separation is cards.footer_gap px, not spaces typed into the string: a gap
    you can measure (verify_output.py looks for a blank column run between the two
    segments) is a rule, a run of spaces is a guess about how wide a space is in a
    font you have not measured at this size.

    verify_output.py measures this same structure, so the line it checks is the line
    that is drawn -- the same reason make_plate.py imports RULE_Y from here instead
    of recomputing it (GOTCHAS 30).

    The whole line is deliberately smaller than the recap list: it is a credit, not
    content, and it must not compete with the topics above it.  Both segments are
    still held to a legible contrast against the card (prefix 7.9:1, URL 9.9:1 at
    20 px against 0x0b0f16), because "small and dim" that nobody can read is not a
    credit.
    """
    txt = _C.get("footer_text", "")
    url = _C.get("footer_url", "")
    if not txt and not url:
        return None
    gap = int(_C.get("footer_gap", 24))
    col_pre = _C.get("footer_color", "0x9aa8b6")
    col_url = _C.get("footer_url_color", "0x79c0ff")
    fs = int(_C.get("footer_fontsize", 20))

    def layout(size):
        segs, x = [], 0
        if txt:
            w = text_w(txt, FONT_R, size)
            segs.append({"text": txt, "font": FONT_R, "color": col_pre, "x": x, "w": w})
            x += w + gap
        if url:
            w = text_w(url, FONT_I, size)
            segs.append({"text": url, "font": FONT_I, "color": col_url, "x": x, "w": w})
            x += w
        return segs, x

    segs, width = layout(fs)
    while fs > 12 and width > CARD_W:
        fs -= 1
        segs, width = layout(fs)
    if width > CARD_W:
        raise SystemExit(f"cards.footer_text + cards.footer_url do not fit the card "
                         f"at {fs}px ({width:.0f} px of {CARD_W} px)")

    y = int(_C.get("footer_y", H_CANVAS - 72))
    if y + fs >= H_CANVAS:
        raise SystemExit(f"cards.footer_y={y} with fontsize={fs} falls off the card "
                         f"({H_CANVAS} px tall)")
    return {"fontsize": fs, "y": y, "gap": gap, "width": width, "segments": segs}


def outro_group(meta, y):
    """
    The course group line on the outro card (e.g. "Группа курса: t.me/LearnToCode").

    Drawn as two segments just like outro_footer(): a roman prefix in TXT_META
    and a slanted blue URL (`0x79c0ff`, FONT_I) separated by an explicit pixel gap
    so the Telegram link gets the same visual treatment as the GitHub repository
    link below it.
    """
    raw = (meta.get("group") or "").strip()
    if not raw:
        return None
    col_pre = TXT_META
    col_url = _C.get("footer_url_color", "0x79c0ff")
    fs = int(RECAP_FS)
    gap = int(_C.get("group_gap", 18))

    if ":" in raw:
        left, right = raw.split(":", 1)
        pre_txt = left.strip() + ":"
        url_txt = right.strip()
    else:
        pre_txt, url_txt = "", raw

    segs, x = [], 0
    if pre_txt:
        w = text_w(pre_txt, FONT_R, fs)
        segs.append({"text": pre_txt, "font": FONT_R, "color": col_pre, "x": x, "w": w})
        x += w + gap
    if url_txt:
        w = text_w(url_txt, FONT_I, fs)
        segs.append({"text": url_txt, "font": FONT_I, "color": col_url, "x": x, "w": w})
        x += w
    return {"fontsize": fs, "y": y, "gap": gap, "width": x, "segments": segs}


def contents_layout(tops):
    """
    (picks, fontsize, [y per row]) for the contents card.

    verify_output.py measures the rows this returns, so the card it checks is the
    card that gets drawn -- same rule as outro_layout().
    """
    n = max(len(tops), 1)
    hfs = _C.get("outro_heading_fontsize", 44)
    while hfs > 24 and text_w(CONTENTS_HEADING, FONT, hfs) > CARD_W:
        hfs -= 2
    top = 170 + hfs + 40
    pitch = (CONTENTS_BOTTOM - top) / n
    fs = min(CONTENTS_FS_MAX, int(pitch / 1.32))
    while fs > 12 and max(text_w(t["title"], FONT_R, fs) for t in tops) > CARD_W - 190:
        fs -= 1
    return list(tops), fs, [int(round(top + i * pitch)) for i in range(n)]


def contents_card():
    """
    The table of contents as a card: same background, accent rule and faces as
    the intro and the outro, one row per topic with its edited timestamp.

    Sizing is measured, not chosen: the row pitch is what is left between the
    heading rule and `cards.contents_bottom`, divided by the number of topics,
    and the title size is the largest that fits that pitch (floor 12 px).  A
    22-topic episode gets 30 px rows at 21 px; a 27-topic one 26 px at 18 px.
    """
    d = CONTENTS_DUR
    tops = [dict(t) for t in json.load(open(
        PR.edit("topics_edited.json"), encoding="utf-8"))["topics"]]
    n = max(len(tops), 1)
    tops, fs, ys = contents_layout(tops)
    hfs = _C.get("outro_heading_fontsize", 44)
    while hfs > 24 and text_w(CONTENTS_HEADING, FONT, hfs) > CARD_W:
        hfs -= 2
    pitch = ys[1] - ys[0] if n > 1 else 0

    v = [f"drawtext=fontfile={FONT}:text='{esc(CONTENTS_HEADING)}'"
         f":fontcolor={ACCENT}:fontsize={hfs}:x={RECAP_X}:y=170",
         f"drawbox=x={RECAP_X}:y={170 + hfs + 16}:w={CARD_W}:h=3:"
         f"color={ACCENT}@0.5:t=fill"]
    for t, y in zip(tops, ys):
        tcs = fmt_tc(t["start"], TC_PAD)
        v.append(f"drawtext=fontfile={FONT_MONO_B}:text='{esc(tcs)}'"
                 f":fontcolor={ACCENT}:fontsize={max(12, fs - 4)}"
                 f":x={RECAP_X}:y={y}")
        v.append(f"drawtext=fontfile={FONT_R}:text='{esc(t['title'])}'"
                 f":fontcolor={TXT_CARD}:fontsize={fs}"
                 f":x={RECAP_X + int(text_w('00:00:00', FONT_MONO_B, max(12, fs - 4))) + CONTENTS_TC_GAP}"
                 f":y={y}")
    v.append("fade=t=in:st=0:d=%.1f,fade=t=out:st=%.1f:d=%.1f"
             % (_T.get("intro_fade_in", 0.8), d - _T.get("intro_fade_out", 0.9),
                _T.get("intro_fade_out", 0.9)))
    print(f"contents: {n} rows, pitch {pitch:.1f} px, title {fs} px, "
          f"timecode {max(12, fs - 4)} px, last row y={ys[-1]}")
    card(v, d, os.path.join(R, "contents.mp4"))


def outro(meta):
    """Recap card. 'выпуск', not 'урок': these are episodes of a course."""
    d = OUTRO_DUR
    picks, fs, ys = outro_layout(json.load(open(
        PR.edit("topics_edited.json"), encoding="utf-8"))["topics"])
    head = _C.get("outro_heading", "Что разобрали в этом выпуске")
    hfs = _C.get("outro_heading_fontsize", 44)
    while hfs > 24 and text_w(head, FONT, hfs) > CARD_W:
        hfs -= 2
    v = [f"drawtext=fontfile={FONT}:text='{esc(head)}'"
         f":fontcolor={ACCENT}:fontsize={hfs}:x={RECAP_X}:y=170",
         f"drawbox=x={RECAP_X}:y={170 + hfs + 16}:w={CARD_W}:h=3:"
         f"color={ACCENT}@0.5:t=fill"]
    for t, y in zip(picks, ys):
        for ln in wrap(t["title"], FONT_R, fs, CARD_W - 60, 1):
            v.append(f"drawtext=fontfile={FONT_R}:text='·  {esc(ln)}'"
                     f":fontcolor={TXT_CARD}:fontsize={fs}:x={RECAP_X}:y={y}")
    y = ys[-1] + int(fs * RECAP_LINE_MULT) + 28
    next_txt = (_C.get("outro_next") or "").strip()
    if next_txt:
        v.append(f"drawtext=fontfile={FONT}:text='{esc(next_txt)}'"
                 f":fontcolor={TXT_MAIN}:fontsize=38:x={RECAP_X}:y={y}")
        grp_y = y + 58
    else:
        grp_y = y
    grp = outro_group(meta, grp_y)
    if grp:
        for s in grp["segments"]:
            v.append(f"drawtext=fontfile={s['font']}:text='{esc(s['text'])}'"
                     f":fontcolor={s['color']}:fontsize={grp['fontsize']}"
                     f":x={RECAP_X + int(round(s['x']))}:y={grp['y']}")
        content_end_y = grp["y"] + grp["fontsize"]
    else:
        content_end_y = grp_y
    foot = outro_footer()
    if foot:
        if foot["y"] < content_end_y + 16:
            raise SystemExit(f"cards.footer_y={foot['y']} collides with the card text "
                             f"above it (ends at {content_end_y})")
        for s in foot["segments"]:
            v.append(f"drawtext=fontfile={s['font']}:text='{esc(s['text'])}'"
                     f":fontcolor={s['color']}:fontsize={foot['fontsize']}"
                     f":x={RECAP_X + int(round(s['x']))}:y={foot['y']}")
    v.append("fade=t=in:st=0:d=%.1f,fade=t=out:st=%.1f:d=%.1f"
             % (_T.get("outro_fade_in", 0.6), d - _T.get("outro_fade_out", 1.6),
                _T.get("outro_fade_out", 1.6)))
    print(f"outro: {len(picks)} recap lines at {fs}px, list ends y={y}"
          + (f", footer {foot['fontsize']}px, {foot['width']:.0f}px total, "
             + " + ".join(
                 f"{s['text'][:12]}… [{os.path.basename(s['font'])[:-4]} "
                 f"{s['color']} {s['w']:.0f}px @x{RECAP_X + int(s['x'])}]"
                 for s in foot["segments"]) + f", gap {foot['gap']}px"
             if foot else ", no footer"))
    card(v, d, os.path.join(R, "outro.mp4"))


def concat():
    lst = os.path.join(R, "concat.txt")
    open(lst, "w").write("file 'intro.mp4'\nfile 'contents.mp4'\n"
                         "file 'content.mp4'\nfile 'outro.mp4'\n")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
         "-c", "copy", "-movflags", "+faststart", os.path.join(R, "final.mp4")],
        PR.log("concat.txt"))
    print("->", os.path.join(R, "final.mp4"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", type=float, default=0)
    ap.add_argument("--only", default="content,intro,contents,outro,concat")
    ap.add_argument("--preset", default="veryfast")
    ap.add_argument("--vaqp", type=int, default=20,
                    help="h264_vaapi global quality (lower = better)")
    PR.add_episode_flag(ap)
    a = ap.parse_args()
    PR.apply_episode_flag(a.episode)
    print(PR.banner("render"))
    _, top, meta = load()
    only = set(x.strip() for x in a.only.split(","))
    if "content" in only:
        content(a.test, a.preset, a.vaqp)
    if "intro" in only:
        intro(meta)
    if "contents" in only:
        contents_card()
    if "outro" in only:
        outro(meta)
    if "concat" in only and not a.test:
        concat()


if __name__ == "__main__":
    main()
