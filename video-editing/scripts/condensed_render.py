#!/usr/bin/env python3
"""
condensed_render.py -- render the condensed episode video: procedurally animated
diagrams (PIL) timed to the cloned-voice narration, then assemble with the
original intro card + a new outro card.

Reads  episodes/<ep>/work/condensed/script.json + narration_meta.json
Writes episodes/<ep>/render_condensed/scene_*.mp4, outro.mp4, final.mp4
"""
import json, math, os, subprocess, sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

V = "/media/timoti/Storage/Work/vidproj"
EP = os.environ.get("VIDPROJ_EPISODE", "01-etl")
E = f"{V}/episodes/{EP}"
C = os.path.abspath(os.environ.get("CONDENSED_DIR", f"{E}/work/condensed"))
R = os.path.abspath(os.environ.get("RENDER_DIR", f"{E}/render_condensed"))
os.makedirs(R, exist_ok=True)

STYLE = json.load(open(f"{V}/style.json", encoding="utf-8"))
W, H, FPS = STYLE["canvas"]["width"], STYLE["canvas"]["height"], STYLE["canvas"]["fps"]

_NAMED = {"white": 0xFFFFFF, "black": 0x000000}
def _pal(v):
    if isinstance(v, str):
        if v in _NAMED:
            return _NAMED[v]
        if v.startswith("0x") and "@" not in v:
            return int(v, 16)
        try:
            return float(v)
        except ValueError:
            return 0xFFFFFF
    return v
PAL = {k: _pal(v) for k, v in STYLE["palette"].items()}
ACC   = PAL["accent"]          # 0x39c6ff
DONE  = PAL["accent_done"]     # green
BG    = 0x0b0f16               # card background used by the original cards
FG    = 0xffffff
FG2   = PAL["text_secondary"]
MUT   = PAL["text_muted"]

F = lambda name: ImageFont.truetype(f"{V}/{STYLE['fonts'][name]}", size)


def font(name, size):
    return ImageFont.truetype(f"{V}/" + STYLE["fonts"][name], size)

FONT_H  = "heading"; FONT_B = "bold"; FONT_R = "regular"; FONT_M = "mono"

# ---------------------------------------------------------------- helpers
def clamp01(x): return max(0.0, min(1.0, x))

def ease(p):  # smoothstep
    p = clamp01(p)
    return p * p * (3 - 2 * p)

CUR = [0.0]  # current scene time, set by the render loop

def prog(*args):
    """Reveal progress for the CURRENT frame time over window [t0, t1].
    Accepts (t0, t1) or legacy 3-arg (ignored_first, t0, t1)."""
    if len(args) == 3:
        _, t0, t1 = args
    else:
        t0, t1 = args
    t = CUR[0]
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return ease((t - t0) / (t1 - t0))

def mix(a, b, f):
    """lerp two RGB tuples"""
    return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))

def rgb(hexv):
    return ((hexv >> 16) & 255, (hexv >> 8) & 255, hexv & 255)

BG_RGB = rgb(BG); ACC_RGB = rgb(ACC); FG2_RGB = rgb(FG2); MUT_RGB = rgb(MUT)
DONE_RGB = rgb(DONE)

def _as_rgb(c):
    return rgb(c) if isinstance(c, int) else c

def fade_col(base_rgb, target_rgb, a):
    return mix(base_rgb, _as_rgb(target_rgb), clamp01(a))

def text(d, xy, s, fnt, col_base=BG_RGB, col_fg=FG2_RGB, alpha=1.0, anchor="la"):
    if alpha <= 0.01:
        return
    d.text(xy, s, font=fnt, fill=fade_col(col_base, col_fg, alpha), anchor=anchor)

def line(d, p0, p1, wdt, col_base=BG_RGB, col_fg=FG2_RGB, alpha=1.0):
    if alpha <= 0.01:
        return
    d.line([p0, p1], width=wdt, fill=fade_col(col_base, col_fg, alpha))

def rule(d, x0, x1, y, wdt=3, col=ACC, alpha=1.0):
    line(d, (x0, y), (x1, y), wdt, BG_RGB, rgb(col) if isinstance(col, int) else col, alpha)

def rrect(d, box, radius, fill_rgb, outline=None, ow=2, alpha=1.0):
    if alpha <= 0.01:
        return
    col = fade_col(BG_RGB, fill_rgb, alpha)
    d.rounded_rectangle(box, radius=radius, fill=col,
                        outline=fade_col(BG_RGB, outline, alpha) if outline else None, width=ow)

def arrow(d, p0, p1, wdt=4, head=16, col_base=BG_RGB, col_fg=FG2_RGB, alpha=1.0):
    if alpha <= 0.01:
        return
    c = fade_col(col_base, col_fg, alpha)
    d.line([p0, p1], width=wdt, fill=c)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for s in (+0.45, -0.45):
        d.line([p1, (p1[0] - head * math.cos(ang + s), p1[1] - head * math.sin(ang + s))],
               width=wdt, fill=c)

def chip(d, cx, cy, s, fnt, pad_x=18, pad_y=10, col=ACC_RGB, alpha=1.0, text_col=None):
    # геометрию считаем всегда (нужна для стрелок), рисуем только при alpha>0
    bb = d.textbbox((0, 0), s, font=fnt)
    if alpha <= 0.01:
        return (cx - bb[2] // 2 - pad_x, cy - bb[3] // 2 - pad_y,
                cx + bb[2] // 2 + pad_x, cy + bb[3] // 2 + pad_y)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    box = (cx - tw / 2 - pad_x, cy - th / 2 - pad_y, cx + tw / 2 + pad_x, cy + th / 2 + pad_y)
    rrect(d, box, radius=(th + 2 * pad_y) // 2, fill_rgb=(18, 34, 52), outline=col, ow=2, alpha=alpha)
    d.text((cx, cy - 1), s, font=fnt,
           fill=fade_col(BG_RGB, text_col or FG2_RGB, alpha), anchor="mm")
    return box

def header(d, idx, total, title, alpha=1.0):
    """scene chrome: index badge + title + rule + progress dots"""
    f_idx = font(FONT_B, 30); f_t = font(FONT_B, 40)
    text(d, (120, 66), f"{idx:02d}", f_idx, alpha=alpha, col_fg=ACC_RGB)
    text(d, (190, 62), title, f_t, alpha=alpha, col_fg=rgb(0xFFFFFF))
    rule(d, 120, W - 120, 132, wdt=3, alpha=alpha * 0.85)
    # progress dots bottom-right
    n = total; r = 6; gap = 22
    x0 = W - 120 - (n - 1) * gap
    for i in range(n):
        col = ACC_RGB if i <= idx else (46, 58, 74)
        d.ellipse((x0 + i * gap - r, H - 60 - r, x0 + i * gap + r, H - 60 + r),
                  fill=fade_col(BG_RGB, col, alpha))

LEAD = 0.35  # с: анимация стартует чуть раньше голоса (компенсация задержки atempo)

def para_windows(meta_scene, D):
    """[(t0,t1)] per paragraph across scene duration D"""
    offs = meta_scene["para_offsets"]
    win = []
    for i in range(len(offs)):
        t0 = max(0.0, offs[i] - LEAD)
        t1 = offs[i + 1] if i + 1 < len(offs) else D
        win.append((t0, t1))
    return win

# ---------------------------------------------------------------- scenes
def sc_agenda(img, d, sc, ms, D):
    """Agenda card: items appear one by one exactly while the lecturer enumerates
    them (the enumeration paragraph drives reveal timing)."""
    win = para_windows(ms, D)
    header(d, 1, len(SCENES), "Что разбираем", alpha=prog(0.0, 0.3, 1.2))
    n = len(sc["items"])
    # reserve 100px at the bottom for the closing line so it never touches the dots
    y0 = 250; step = (H - 380 - 100) / max(n, 1)
    # item font shrinks with the step so dense agendas never overlap
    f_it = font(FONT_R, min(34, max(18, int(step * 0.82))))
    # enumeration window: paragraph that lists topics (para index 1 if present,
    # otherwise the first half of the scene)
    e0, e1 = win[1] if len(win) > 1 else (D * 0.1, D * 0.6)
    span = max(e1 - e0, 4.0)
    for i, item in enumerate(sc["items"]):
        t_item = e0 + span * (i / n)
        a = prog(t_item, t_item + 1.0)
        y = y0 + i * step
        d.ellipse((150, y - 7, 164, y + 7), fill=fade_col(BG_RGB, ACC_RGB, a))
        text(d, (200, y - 22), item, f_it, alpha=a)
    # closing note with the following paragraph
    if len(win) > 2:
        t2 = win[2][0]
        a2 = prog(t2, t2 + 1.2)
        closing = sc.get("closing",
                         "Данные сегодня используются всюду: превращаем хаос в порядок, в котором можно работать")
        # auto-shrink until the closing fits; if still too long, wrap to 2 lines
        avail_w = W - 200 - 120
        fsize = 30
        while fsize > 22 and d.textlength(closing, font=font(FONT_R, fsize)) > avail_w:
            fsize -= 1
        f_clo = font(FONT_R, fsize)
        if d.textlength(closing, font=f_clo) > avail_w:
            # wrap at word boundary into two lines
            words = closing.split()
            mid = len(words) // 2
            best = None
            for cut in range(max(1, mid - 6), min(len(words), mid + 6)):
                l1 = " ".join(words[:cut]); l2 = " ".join(words[cut:])
                wmax = max(d.textlength(l1, font=f_clo), d.textlength(l2, font=f_clo))
                if best is None or wmax < best[0]:
                    best = (wmax, l1, l2)
            text(d, (200, y0 + n * step + 16), best[1], f_clo, alpha=a2, col_fg=MUT_RGB)
            text(d, (200, y0 + n * step + 16 + fsize + 8), best[2], f_clo, alpha=a2, col_fg=MUT_RGB)
        else:
            text(d, (200, y0 + n * step + 24), closing,
                 f_clo, alpha=a2, col_fg=MUT_RGB)

def sc_axis(img, d, sc, ms, D):
    """Structure scale: everything appears exactly when the lecturer mentions it."""
    win = para_windows(ms, D)
    header(d, 2, len(SCENES), sc["header"], prog(0, 0.6, 1.4))
    ax_y = 560; x0, x1 = 180, W - 180
    span_w = x1 - x0
    def fx(f): return int(x0 + span_w * f)
    def wp(i, frac, dur=1.8):
        t = win[i][0] + (win[i][1] - win[i][0]) * frac
        return prog(t, t + dur)
    # --- para 0: the axis itself is drawn while "Представьте ось" is said
    a_line = ease(clamp01((CUR[0] - 0.4) / 2.2))
    reach = x0 + span_w * a_line
    line(d, (x0, ax_y), (reach, ax_y), 5, BG_RGB, rgb(0xD8E2EC), 1.0)
    if reach > x0 + 40:
        arrow(d, (reach - 1, ax_y), (reach + 1, ax_y), 6, 18, BG_RGB, rgb(0xD8E2EC), 1.0)
    # left zone label — "Слева — данные, которые мы не можем назвать структурированными"
    aa = wp(0, 0.22)
    text(d, (fx(0.05), ax_y - 60), "неструктурированные", font(FONT_B, 34), alpha=aa, anchor="ma", col_fg=MUT_RGB)
    # (градиентная полоса убрана: одна шкала — только линия оси со стрелкой)
    # right zone label — "Справа — структурированные данные: Питон, SQL..."
    aa = wp(0, 0.62)
    text(d, (fx(0.97), ax_y - 60), "структурированные", font(FONT_B, 34), alpha=aa, anchor="ma", col_fg=rgb(0xD8E2EC))
    # --- para 1: live examples in the order they are spoken
    f_c = font(FONT_R, 27)
    chips = [
        ("видео / MP4",         fx(0.06), ax_y + 120, MUT_RGB, 0.03),
        ("MP3-аудио",           fx(0.27), ax_y + 195, MUT_RGB, 0.30),
        ("текст, лог переписки", fx(0.48), ax_y + 120, FG2_RGB, 0.50),
        ("CSV-файл",            fx(0.67), ax_y + 195, ACC_RGB, 0.66),
        ("таблица в базе данных", fx(0.88), ax_y + 120, ACC_RGB, 0.80),
    ]
    for s_, cx, cy, col, frac in chips:
        aa = wp(1, frac)
        chip(d, cx, cy, s_, f_c, col=col, alpha=aa)
    # mini table glyph drawn at the structured end when "таблица" is mentioned
    aa = wp(1, 0.86, 2.0)
    if aa > 0.01:
        gx, gy, gw, gh = fx(0.90), ax_y - 190, 130, 90
        rrect(d, (gx, gy, gx + gw, gy + gh), 6, (18, 34, 52), outline=ACC, alpha=aa)
        for k in (1, 2):
            line(d, (gx, gy + gh * k / 3), (gx + gw, gy + gh * k / 3), 2, BG_RGB, ACC, aa * 0.8)
        for k in (1, 2):
            line(d, (gx + gw * k / 3, gy), (gx + gw * k / 3, gy + gh), 2, BG_RGB, ACC, aa * 0.8)
    # --- para 2: "Между крайностями — полуструктурированные" -> center zone lights up
    aa = wp(2, 0.0, 1.2)
    za, zb = fx(0.34), fx(0.66)
    if aa > 0.01:
        d.rectangle((za, ax_y - 34, zb, ax_y + 34), fill=fade_col(BG_RGB, (20, 78, 120), aa * 0.55))
        line(d, (za, ax_y - 6), (za, ax_y + 46), 3, BG_RGB, ACC_RGB, aa)
        line(d, (zb, ax_y - 6), (zb, ax_y + 46), 3, BG_RGB, ACC_RGB, aa)
    text(d, ((x0 + x1) // 2, ax_y - 96), "полуструктурированные", font(FONT_B, 34), alpha=aa, anchor="ma", col_fg=ACC_RGB)
    # --- para 3: "процессы двигают данные вправо" — moving marker + arrow
    aa = wp(3, 0.10, 2.5)
    arrow(d, (fx(0.30), ax_y + 300), (fx(0.75), ax_y + 300), 4, 14, BG_RGB, DONE_RGB, aa * 0.9)
    text(d, ((fx(0.30) + fx(0.75)) // 2, ax_y + 244), "процессы двигают данные вправо", font(FONT_R, 26), alpha=aa, anchor="ma", col_fg=DONE_RGB)
    if aa > 0.05:
        # marker travels left->right during this paragraph
        travel = ease(clamp01((CUR[0] - win[3][0]) / max(win[3][1] - win[3][0], 4)))
        mx = int(fx(0.08) + (fx(0.92) - fx(0.08)) * travel)
        d.polygon([(mx, ax_y - 26), (mx - 11, ax_y - 48), (mx + 11, ax_y - 48)],
                  fill=fade_col(BG_RGB, DONE_RGB, aa))

def sc_table(img, d, sc, ms, D):
    win = para_windows(ms, D)
    header(d, 3, len(SCENES), sc["header"], prog(0, 0.6, 1.4))
    # table
    tx, ty, cw, rh = 170, 250, 235, 78
    cols = ["id", "имя", "дата", "сумма"]
    types = ["INTEGER", "VARCHAR", "DATE", "FLOAT"]
    a = prog(D * 0.04, D * 0.04 + 2.5)
    for ci, cname in enumerate(cols):
        x = tx + ci * cw
        rrect(d, (x, ty, x + cw - 8, ty + 60), 8, (18, 34, 52), outline=(70, 92, 118), alpha=a)
        text(d, (x + 14, ty + 12), cname, font(FONT_B, 28), alpha=a)
        text(d, (x + 14, ty + 66), types[ci], font(FONT_M, 20), alpha=prog(D * 0.06, D * 0.06 + 2.5), col_fg=MUT_RGB)
    rows = [("1", "Анна", "2026-11-03", "120.50"),
            ("2", "Борис", "2026-11-04", "80.00"),
            ("3", "Вера", "2026-11-05", "310.75")]
    # highlight first (under the text)
    t_f = win[0][1] - 4.0
    aa_hl = prog(t_f, t_f + 1.5)
    y_hl = ty + 100 + 2 * rh
    rrect(d, (tx - 8, y_hl - 6, tx + 4 * cw - 8, y_hl + 44), 8, (12, 44, 78), outline=ACC, alpha=aa_hl)
    for ri, row in enumerate(rows):
        y = ty + 100 + ri * rh
        aa = prog(D * 0.08 + ri * 0.5, D * 0.08 + ri * 0.5 + 2.0)
        for ci, val in enumerate(row):
            x = tx + ci * cw
            text(d, (x + 14, y + 6), val, font(FONT_R, 28), alpha=aa, col_fg=FG2_RGB)
    text(d, (tx, y_hl + 56), "фильтр: сумма > 100", font(FONT_M, 24), alpha=aa_hl, col_fg=ACC_RGB)
    # right column: notes (wrapped lines)
    f_n = font(FONT_R, 26)
    notes = [
        (["CSV: строки + запятые —", "но без типов и ограничений"], MUT_RGB, win[1][0]),
        (["В файле легко искать", "зависимости между колонками"], FG2_RGB, win[1][0] + (win[1][1] - win[1][0]) * 0.45),
        (["Картинка: таблица «нарисована» —", "извлечь = машинное обучение"], MUT_RGB, win[2][0]),
    ]
    for ni, (lines_, col, t0) in enumerate(notes):
        aa = prog(t0, t0 + 1.6)
        for li, s_ in enumerate(lines_):
            text(d, (1230, 280 + ni * 150 + li * 40), s_, f_n, alpha=aa, col_fg=col)
    # bottom: volume comparison: книга 2MB vs фильм 2GB
    t0 = win[4][0] if len(win) > 4 else D * 0.7
    aa = prog(t0, t0 + 1.8)
    text(d, (tx, 660), "книга: ~2 МБ", font(FONT_B, 30), alpha=aa, col_fg=DONE_RGB)
    bar1 = int(420 * ease(clamp01((D - t0) / 2.5)))
    rrect(d, (tx + 260, 672, tx + 260 + max(bar1, 4), 700), 8, (30, 90, 60), alpha=aa)
    aa2 = prog(t0 + 1.5, t0 + 3.0)
    text(d, (tx, 730), "фильм: ~2 ГБ", font(FONT_B, 30), alpha=aa2, col_fg=rgb(0xFF9E64))
    bar2 = int(min(1350, 200 + 1150 * ease(clamp01((D - t0 - 1.5) / 3.0))))
    rrect(d, (tx + 260, 742, tx + 260 + max(bar2, 4), 770), 8, (120, 70, 40), alpha=aa2)

def sc_chat(img, d, sc, ms, D):
    win = para_windows(ms, D)
    header(d, 4, len(SCENES), sc["header"], prog(0, 0.6, 1.4))
    msgs = [("2026-12-01 10:12", "Анна", "встреча переносится на вторник?"),
            ("2026-12-01 10:15", "Игорь", "да, давай в 11:00"),
            ("2026-12-01 10:16", "Анна", "ок, подтверждаю")]
    f_meta = font(FONT_M, 24); f_msg = font(FONT_R, 30)
    for i, (dt, who, msg) in enumerate(msgs):
        a = prog(D * 0.05 + i * 1.2, D * 0.05 + i * 1.2 + 1.8)
        y = 230 + i * 120
        rrect(d, (170, y, 900, y + 96), 14, (16, 24, 36), outline=(52, 68, 90), alpha=a)
        text(d, (195, y + 12), f"{dt} · {who}", f_meta, alpha=a, col_fg=MUT_RGB)
        text(d, (195, y + 48), msg, f_msg, alpha=a)
    # extracted attribute chips on p1 tail
    t0 = win[0][1] - 5.0
    for j, (lbl, val) in enumerate([("дата", "2026-12-01"), ("автор", "Анна / Игорь"), ("текст", "сообщение")]):
        aa = prog(t0 + j * 1.0, t0 + j * 1.0 + 1.4)
        chip(d, 1150 + j * 260, 300, f"{lbl}: {val}", font(FONT_R, 24), alpha=aa, col=ACC_RGB)
    # flow: поток -> разбор -> структура (p2); arrows measured chip-to-chip
    t0 = win[1][0] if len(win) > 1 else D * 0.4
    aa = prog(t0, t0 + 1.6)
    labels = ["поток сообщений", "разбор на события", "структура ≈ база данных"]
    boxes = [chip(d, 250 + j * 560, 640, s, font(FONT_B, 30), alpha=0.0) for j, s in enumerate(labels)]
    for j, s in enumerate(labels):
        chip(d, 250 + j * 560, 640, s, font(FONT_B, 30), alpha=prog(t0 + j * 1.2, t0 + j * 1.2 + 1.4))
        if j < 2:
            arrow(d, (boxes[j][2] + 16, 640), (boxes[j + 1][0] - 30, 640), 4, 14, BG_RGB, ACC_RGB,
                  prog(t0 + j * 1.2 + 0.6, t0 + j * 1.2 + 1.8))
    # p5: текст книги режется (p3->p5 windows)
    t0 = win[2][0] if len(win) > 2 else D * 0.6
    aa = prog(t0, t0 + 1.6)
    text(d, (250, 800), "художественный текст: части → главы → абзацы → предложения → слова", font(FONT_R, 30), alpha=aa, col_fg=MUT_RGB)

def sc_lake(img, d, sc, ms, D):
    win = para_windows(ms, D)
    header(d, 5, len(SCENES), sc["header"], prog(0, 0.6, 1.4))
    # depth bands: deep (left) -> shallow pond (right)
    a = prog(D * 0.03, D * 0.03 + 2.5)
    bx0, bx1, by0, by1 = 150, W - 150, 380, 760
    for f_ in range(0, bx1 - bx0, 5):
        t = f_ / (bx1 - bx0)
        col = mix((8, 24, 48), (16, 78, 120), ease(t))
        # waterline drops toward the pond on the right
        top = by0 + int(120 * ease(clamp01((t - 0.65) / 0.35)))
        d.rectangle((bx0 + f_, top, bx0 + f_ + 5, by1), fill=fade_col(BG_RGB, col, a))
    labels = [("глубина океана", bx0 + 200, MUT_RGB), ("озеро / речка", (bx0 + bx1) // 2, ACC_RGB), ("управляемый пруд", bx1 - 260, DONE_RGB)]
    f_l = font(FONT_B, 34)
    for s, cx, col in labels:
        text(d, (cx, by0 - 50), s, f_l, alpha=a, anchor="ma", col_fg=col)
    # fish dots in deep zone, boat silhouette mid, fence/pond right
    import random
    rnd = random.Random(7)
    for i in range(14):
        fx = bx0 + 60 + rnd.random() * 500; fy = by0 + 80 + rnd.random() * 300
        aa = prog(D * 0.08 + i * 0.12, D * 0.08 + i * 0.12 + 0.8)
        d.ellipse((fx, fy, fx + 14, fy + 6), fill=fade_col(BG_RGB, (120, 150, 175), aa))
    for i in range(5):
        fx = bx1 - 320 + rnd.random() * 180; fy = by1 - 90 + rnd.random() * 60
        aa = prog(D * 0.10 + i * 0.15, D * 0.10 + i * 0.15 + 0.8)
        d.ellipse((fx, fy, fx + 12, fy + 5), fill=fade_col(BG_RGB, DONE_RGB, aa))
    # ETL chain over the water (p2): судно -> порт -> завод
    t0 = win[1][0] if len(win) > 1 else D * 0.5
    steps = [("судно: экстракт", bx0 + 320), ("порт: выгрузка", (bx0 + bx1) // 2), ("завод: трансформация", bx1 - 340)]
    sboxes = [chip(d, x, by0 - 140, s, font(FONT_R, 28), alpha=0.0) for s, x in steps]
    for j, (s, x) in enumerate(steps):
        aa = prog(t0 + j * 1.4, t0 + j * 1.4 + 1.5)
        chip(d, x, by0 - 140, s, font(FONT_R, 28), alpha=aa)
        if j < 2:
            arrow(d, (sboxes[j][2] + 16, by0 - 140), (sboxes[j + 1][0] - 30, by0 - 140), 4, 13,
                  BG_RGB, ACC_RGB, prog(t0 + j * 1.4 + 0.7, t0 + j * 1.4 + 2.0))

def sc_etl(img, d, sc, ms, D):
    win = para_windows(ms, D)
    header(d, 6, len(SCENES), sc["header"], prog(0, 0.6, 1.4))
    # top: E-T-L chevrons, twice, with moving arrow toward 'структура'
    y = 330; bw, bh, gap = 200, 96, 70
    seq = ["E", "T", "L"]
    full = ["ETL-1", "ETL-2", "ETL-3"]
    x = 180
    letters = []
    for c in seq:
        letters.append((x, c)); x += bw + gap
    for k, (xx, ch) in enumerate(letters):
        a = prog(D * 0.05 + k * 0.9, D * 0.05 + k * 0.9 + 1.4)
        rrect(d, (xx, y, xx + bw, y + bh), 12, (18, 34, 52), outline=ACC, alpha=a)
        text(d, (xx + bw / 2, y + bh / 2 - 4), ch, font(FONT_B, 46), alpha=a, anchor="mm", col_fg=ACC_RGB)
    for j in range(2):
        xx = x + 40 + j * (bw + gap + 120)
        a = prog(D * 0.09 + j * 1.0, D * 0.09 + j * 1.0 + 1.4)
        for c in seq:
            rrect(d, (xx, y, xx + bw // 2 - 8, y + bh), 10, (16, 28, 44), outline=(70, 92, 118), alpha=a)
            text(d, (xx + bw // 4 - 4, y + bh / 2 - 3), c, font(FONT_B, 34), alpha=a, anchor="mm", col_fg=MUT_RGB)
            xx += bw // 2 + 8
    small_end = xx  # right edge of the last small ETL group
    # (декоративная длинная стрелка убрана: места справа нет, смысл несёт подпись)
    text(d, (small_end - 150, y - 48), "структура →", font(FONT_B, 30), alpha=prog(D * 0.16, D * 0.16 + 1.4), col_fg=DONE_RGB)
    # middle: what each letter does (p1..p2 windows)
    notes = [("Extract — взять, отсеять шум и баннеры", win[1][0]),
             ("Transform — разбить, очистить, конвертировать", win[2][0] if len(win) > 2 else D * 0.5),
             ("Load — положить туда, откуда удобно забирать", win[2][1] - 3.5 if len(win) > 2 else D * 0.6)]
    f_n = font(FONT_R, 30)
    for i, (s, t0) in enumerate(notes):
        aa = prog(t0, t0 + 1.6)
        text(d, (180, 500 + i * 74), s, f_n, alpha=aa)
    # bottom: MP3 -> текст -> таблица -> SQL (p3 tail)
    t0 = win[3][0] if len(win) > 3 else D * 0.65
    chain = ["MP3", "текст", "таблица", "SQL"]
    xx = 220
    cboxes = []
    for j, s in enumerate(chain):
        cboxes.append(chip(d, xx, 850, s, font(FONT_B, 32), alpha=0.0,
                           col=DONE_RGB if j == len(chain) - 1 else ACC_RGB))
        xx += 440
    for j, s in enumerate(chain):
        aa = prog(t0 + j * 1.3, t0 + j * 1.3 + 1.3)
        chip(d, 220 + j * 440, 850, s, font(FONT_B, 32), alpha=aa,
             col=DONE_RGB if j == len(chain) - 1 else ACC_RGB)
        if j < len(chain) - 1:
            arrow(d, (cboxes[j][2] + 16, 850), (cboxes[j + 1][0] - 30, 850), 4, 13,
                  BG_RGB, ACC_RGB, prog(t0 + j * 1.3 + 0.7, t0 + j * 1.3 + 1.9))

def sc_tree(img, d, sc, ms, D):
    win = para_windows(ms, D)
    header(d, 7, len(SCENES), sc["header"], prog(0, 0.6, 1.4))
    # root T at left-center; four branches right (единый шрифт подписей 28,
    # отступы в рамках одинаковые)
    rx, ry = 290, 560
    a = prog(win[1][0], win[1][0] + 1.6)   # T показывается когда говорят "буква T распадается"
    rrect(d, (rx - 120, ry - 85, rx + 120, ry + 85), 16, (18, 34, 52), outline=ACC, alpha=a)
    text(d, (rx, ry - 22), "T", font(FONT_B, 64), alpha=a, anchor="mm", col_fg=ACC_RGB)
    text(d, (rx, ry + 48), "трансформация", font(FONT_R, 26), alpha=a, anchor="ma", col_fg=MUT_RGB)
    branches = [
        ("Очистка", "дубликаты · обрывки · мусор", win[1]),
        ("Токенизация", "монолит → слова, предложения, поля", win[2]),
        ("Фильтрация", "по признакам предметной области", win[4]),
        ("Обогащение", "+ данные из внешних источников", win[5]),
    ]
    f_b = font(FONT_B, 32); f_s = font(FONT_R, 28)
    for i, (name, sub, wdw) in enumerate(branches):
        yy = 260 + i * 150
        aa = prog(wdw[0] + 0.4, wdw[0] + 1.8)
        arrow(d, (rx + 125, ry), (680, yy), 3, 12, BG_RGB, (110, 132, 158), aa * 0.8)
        rrect(d, (680, yy - 55, 1220, yy + 55), 12, (16, 24, 36), outline=(70, 92, 118), alpha=aa)
        text(d, (710, yy - 38), name, f_b, alpha=aa, col_fg=ACC_RGB)
        text(d, (710, yy + 6), sub, f_s, alpha=aa, col_fg=MUT_RGB)
    # examples: валюты (обогащение), нормализация адресов/телефонов — под ветками
    ex = [("₽ ₴ → $ €", "обогащение: курсы из внешнего сервиса", win[5][0] + 2.0),
          ("+380 / +375", "нормализация: международный формат", win[4][0] + 2.0)]
    for i, (s1, s2, t0) in enumerate(ex):
        aa = prog(t0, t0 + 1.6)
        text(d, (700, 850 + i * 90), s1, font(FONT_B, 30), alpha=aa, col_fg=DONE_RGB)
        text(d, (700, 888 + i * 90), s2, font(FONT_R, 24), alpha=aa, col_fg=MUT_RGB)

def sc_agg(img, d, sc, ms, D):
    win = para_windows(ms, D)
    header(d, 8, len(SCENES), sc["header"], prog(0, 0.6, 1.4))
    # aggregation: 3 pages -> 1 JSON
    t0 = D * 0.05
    for i in range(3):
        yy = 250 + i * 110
        aa = prog(t0 + i * 0.9, t0 + i * 0.9 + 1.3)
        rrect(d, (200, yy, 460, yy + 80), 10, (16, 24, 36), outline=(70, 92, 118), alpha=aa)
        text(d, (330, yy + 32), f"страница {i+1}", font(FONT_R, 26), alpha=aa, anchor="mm", col_fg=MUT_RGB)
        arrow(d, (470, yy + 40), (820, 420), 3, 11, BG_RGB, ACC_RGB, prog(t0 + 1.5 + i * 0.5, t0 + 2.6 + i * 0.5))
    aa = prog(t0 + 3.2, t0 + 4.4)
    rrect(d, (830, 340, 1150, 500), 12, (18, 34, 52), outline=ACC, alpha=aa)
    text(d, (990, 386), "один JSON", font(FONT_B, 32), alpha=aa, anchor="mm", col_fg=ACC_RGB)
    text(d, (990, 444), "агрегация: страницы", font(FONT_R, 26), alpha=aa, anchor="mm", col_fg=MUT_RGB)
    text(d, (990, 476), "одного сайта", font(FONT_R, 26), alpha=aa, anchor="mm", col_fg=MUT_RGB)
    # integration: two different sources -> one table
    t1 = win[1][0] if len(win) > 1 else D * 0.45
    for i, (lbl, yy) in enumerate([("сайт A", 620), ("база B", 740)]):
        aa = prog(t1 + i * 0.9, t1 + i * 0.9 + 1.3)
        rrect(d, (200, yy, 460, yy + 80), 10, (16, 24, 36), outline=(70, 92, 118), alpha=aa)
        text(d, (330, yy + 32), lbl, font(FONT_R, 26), alpha=aa, anchor="mm", col_fg=MUT_RGB)
        arrow(d, (470, yy + 40), (820, 700), 3, 11, BG_RGB, DONE_RGB, prog(t1 + 1.5 + i * 0.5, t1 + 2.6 + i * 0.5))
    aa = prog(t1 + 3.2, t1 + 4.4)
    rrect(d, (830, 610, 1150, 790), 12, (18, 44, 36), outline=DONE, alpha=aa)
    text(d, (990, 656), "одна таблица", font(FONT_B, 32), alpha=aa, anchor="mm", col_fg=DONE_RGB)
    text(d, (990, 714), "интеграция: разные", font(FONT_R, 26), alpha=aa, anchor="mm", col_fg=MUT_RGB)
    text(d, (990, 746), "источники", font(FONT_R, 26), alpha=aa, anchor="mm", col_fg=MUT_RGB)
    # scraping volumes (p3 tail): GB -> MB
    t2 = win[2][1] - 6.0 if len(win) > 2 else D * 0.75
    aa = prog(t2, t2 + 1.5)
    text(d, (1320, 300), "scraping:", font(FONT_B, 30), alpha=aa)
    text(d, (1320, 348), "ГБ трафика →", font(FONT_R, 28), alpha=prog(t2 + 1, t2 + 2.2), col_fg=MUT_RGB)
    text(d, (1320, 396), "MB чистого JSON", font(FONT_R, 28), alpha=prog(t2 + 2, t2 + 3.2), col_fg=DONE_RGB)

def sc_lifecycle(img, d, sc, ms, D):
    win = para_windows(ms, D)
    header(d, 9, len(SCENES), sc["header"], prog(0, 0.6, 1.4))
    ox, oy = 220, 760          # origin (t axis baseline)
    ax_x1, ax_y0 = W - 220, 230
    a = prog(D * 0.03, D * 0.03 + 2.2)
    line(d, (ox, oy), (ax_x1, oy), 4, BG_RGB, rgb(0xD8E2EC), a)          # t axis
    arrow(d, (ax_x1 - 1, oy), (ax_x1 + 1, oy), 5, 15, BG_RGB, rgb(0xD8E2EC), a)
    line(d, (ox, oy), (ox, ax_y0), 4, BG_RGB, rgb(0xD8E2EC), a)          # V axis
    arrow(d, (ox, ax_y0 + 1), (ox, ax_y0 - 1), 5, 15, BG_RGB, rgb(0xD8E2EC), a)
    text(d, (ax_x1 - 30, oy + 26), "t", font(FONT_M, 28), alpha=a, col_fg=MUT_RGB)
    text(d, (ox + 40, ax_y0 - 40), "объём работы / данных", font(FONT_R, 24), alpha=a, col_fg=MUT_RGB)
    # milestones t0..t5
    miles = [ox + int((ax_x1 - ox) * f) for f in (0.02, 0.18, 0.36, 0.54, 0.72, 0.9)]
    for i, mx in enumerate(miles):
        aa = prog(D * 0.05 + i * 0.35, D * 0.05 + i * 0.35 + 1.0)
        line(d, (mx, oy), (mx, oy - 14), 3, BG_RGB, MUT_RGB, aa)
        text(d, (mx, oy + 20), f"t{i}", font(FONT_M, 24), alpha=aa, anchor="ma", col_fg=MUT_RGB)
    # descending work curve through milestones
    pts = []
    ys = [oy - 520, oy - 430, oy - 330, oy - 240, oy - 160, oy - 90]
    for mx, yy in zip(miles, ys):
        pts.append((mx, yy))
    reveal = ease(clamp01((D * 0.9 - D * 0.1) and (D - 2.0) / max(D * 0.45, 4)))
    n_pts = max(2, int(len(pts) * reveal) + 1)
    curve = pts[:n_pts]
    if len(curve) >= 2:
        d.line(curve, width=6, fill=fade_col(BG_RGB, (0xE8EEF5), a))
    # shaded stage areas S1..S4 (appear over time under the curve)
    for i in range(4):
        x_a, x_b = miles[i], miles[i + 1]
        y_a, y_b = ys[i], ys[i + 1]
        # стартуют, когда голос начинает говорить о соответствующем этапе
        aa = prog(win[i + 1][0] - 1.0, win[i + 1][0] + 1.0) if len(win) > i + 1 else prog(D * (0.35 + i * 0.12), D * (0.35 + i * 0.12) + 1.6)
        poly = [(x_a, oy), (x_a, y_a), (x_b, y_b), (x_b, oy)]
        if aa > 0.02:
            col = mix(BG_RGB, (34, 74, 118), aa * (0.85 - i * 0.14))
            d.polygon(poly, fill=col)
            text(d, ((x_a + x_b) // 2, oy - 60), f"S{i+1}", font(FONT_B, 30), alpha=aa, anchor="mm", col_fg=ACC_RGB)
    # rising red structure line (p2 window)
    t0 = win[1][0] if len(win) > 1 else D * 0.4
    aa = prog(t0, t0 + 2.5)
    rpts = [(miles[0], oy - 60)]
    for mx in miles[1:]:
        rpts.append((mx, oy - 60 - int(430 * ease(clamp01((mx - miles[0]) / (miles[-1] - miles[0]))))))
    if aa > 0.02 and len(rpts) >= 2:
        d.line(rpts, width=5, fill=fade_col(BG_RGB, rgb(0xFF5C5C), aa))
    text(d, (miles[-1] - 160, oy - 540), "структура ↑", font(FONT_B, 28), alpha=prog(t0 + 2.5, t0 + 3.5), col_fg=rgb(0xFF8A8A))
    # tools zones under axis (p5 window)
    t1 = win[4][0] if len(win) > 4 else D * 0.7
    aa = prog(t1, t1 + 2.0)
    midx = (miles[2] + miles[3]) // 2
    text(d, ((ox + midx) // 2, oy + 66), "Python · Spark · NoSQL · облака", font(FONT_R, 26), alpha=aa, anchor="ma", col_fg=MUT_RGB)
    text(d, ((midx + ax_x1) // 2, oy + 66), "SQL · реляц. БД · Power BI", font(FONT_R, 26), alpha=prog(t1 + 1.2, t1 + 3.0), anchor="ma", col_fg=ACC_RGB)
    # layers strip (p3 window): сырьё -> data lake -> staging -> warehouse -> отчёт
    t2 = win[2][0] if len(win) > 2 else D * 0.5
    ly = H - 170
    chain = ["сырые файлы", "data lake", "staging", "warehouse", "отчёт"]
    xx = ox + 40
    lboxes = []
    for j, s in enumerate(chain):
        lboxes.append(chip(d, xx + 90, ly, s, font(FONT_R, 24), alpha=0.0,
                           col=ACC_RGB if j < 4 else DONE_RGB))
        xx += 280
    xx = ox + 40
    for j, s in enumerate(chain):
        aa2 = prog(t2 + j * 1.1, t2 + j * 1.1 + 1.2)
        chip(d, xx + 90, ly, s, font(FONT_R, 24), alpha=aa2, col=ACC_RGB if j < 4 else DONE_RGB)
        if j < 4:
            arrow(d, (lboxes[j][2] + 14, ly), (lboxes[j + 1][0] - 26, ly), 3, 10,
                  BG_RGB, ACC_RGB, prog(t2 + j * 1.1 + 0.6, t2 + j * 1.1 + 1.6))
        xx += 280
    # user figure at the end (p5 tail)
    t3 = win[5][0] if len(win) > 5 else D * 0.85
    aa = prog(t3, t3 + 1.6)
    ux, uy = ax_x1 - 90, oy - 150
    d.ellipse((ux - 14, uy - 46, ux + 14, uy - 18), outline=fade_col(BG_RGB, DONE_RGB, aa), width=4)
    line(d, (ux, uy - 16), (ux, uy + 26), 4, BG_RGB, DONE_RGB, aa)
    text(d, (ux, uy - 84), "пользователь", font(FONT_R, 22), alpha=aa, anchor="ma", col_fg=DONE_RGB)

def sc_summary(img, d, sc, ms, D):
    win = para_windows(ms, D)
    header(d, 10, len(SCENES), sc["header"], prog(0, 0.6, 1.4))
    items = [
        "Данные: неструктурированные → полуструктурированные → структурированные",
        "ETL двигает данные вправо: очистка · разбиение · фильтрация · обогащение",
        "Агрегация и интеграция собирают многое в одно",
        "С течение проекта: объём ↓, структура ↑, инструментов всё «правее»",
        "Цель любого процесса — порядок и качество данных",
    ]
    f_it = font(FONT_R, 32)
    for i, s in enumerate(items):
        a = prog(D * (0.06 + 0.15 * i), D * (0.06 + 0.15 * i) + 1.6)
        y = 260 + i * 96
        d.ellipse((170, y - 6, 182, y + 6), fill=fade_col(BG_RGB, ACC_RGB, a))
        text(d, (220, y - 20), s, f_it, alpha=a)
    # final mini axis with shift arrow
    t0 = D * 0.75
    aa = prog(t0, t0 + 1.6)
    ax_y = 820; x0, x1 = 300, W - 300
    line(d, (x0, ax_y), (x1, ax_y), 4, BG_RGB, rgb(0xD8E2EC), aa)
    arrow(d, (x1 - 1, ax_y), (x1 + 1, ax_y), 5, 14, BG_RGB, rgb(0xD8E2EC), aa)
    text(d, (x0 + 40, ax_y - 44), "неструкт.", font(FONT_R, 26), alpha=aa, anchor="ma", col_fg=MUT_RGB)
    text(d, (x1 - 40, ax_y - 44), "структ.", font(FONT_R, 26), alpha=aa, anchor="ma", col_fg=DONE_RGB)
    d.ellipse((x0 + 90, ax_y - 8, x0 + 106, ax_y + 8), fill=fade_col(BG_RGB, MUT_RGB, aa))
    arrow(d, (x0 + 130, ax_y + 44), (x1 - 120, ax_y + 44), 4, 13, BG_RGB, DONE_RGB, prog(t0 + 1.5, t0 + 3.0))

# ------------------------------------------------- generic data-driven scenes
# These read sc["data"] so new episodes reuse the pipeline without new code.
# Layout rules (§8 CONDENSED.md): uniform caption size, equal padding, no overflow.

def _hdr(d, sc, D):
    header(d, sc.get("_idx", 1), len(SCENES), sc["header"], prog(0, 0.6, 1.4))

def sc_bullets(img, d, sc, ms, D):
    """List of items (title + optional sub), revealed one per paragraph window."""
    win = para_windows(ms, D)
    _hdr(d, sc, D)
    items = sc.get("data", {}).get("items", [])
    f_t = font(FONT_B, 34); f_s = font(FONT_R, 28)
    n = len(items)
    y0 = 240; dy = min(120, (H - 320) // max(n, 1))
    for i, it in enumerate(items):
        wdw = win[i] if i < len(win) else (D * 0.5, D)
        aa = prog(wdw[0] + 0.3, wdw[0] + 1.6)
        y = y0 + i * dy
        d.ellipse((170, y - 6, 182, y + 6), fill=fade_col(BG_RGB, ACC_RGB, aa))
        text(d, (220, y - 22), it["title"], f_t, alpha=aa, col_fg=ACC_RGB)
        if it.get("sub"):
            text(d, (220, y + 22), it["sub"], f_s, alpha=aa, col_fg=MUT_RGB)

def sc_chain(img, d, sc, ms, D):
    """Horizontal chain of chips revealed per paragraph; arrows between."""
    win = para_windows(ms, D)
    _hdr(d, sc, D)
    steps = sc.get("data", {}).get("steps", [])
    fnt = font(FONT_B, 30)
    cy = 560; n = len(steps)
    # measure widths to lay out evenly
    ws = []
    for s in steps:
        bb = d.textbbox((0, 0), s, font=fnt)
        ws.append(bb[2] - bb[0] + 36)
    total = sum(ws) + 60 * (n - 1)
    x = (W - total) // 2
    prev_right = None
    for i, s in enumerate(steps):
        wdw = win[i] if i < len(win) else (D * 0.5, D)
        aa = prog(wdw[0] + 0.3, wdw[0] + 1.6)
        cx = x + ws[i] // 2
        if prev_right is not None and aa > 0.02:
            arrow(d, (prev_right + 8, cy), (cx - ws[i] // 2 - 8, cy), 4, 13, BG_RGB, ACC_RGB, aa)
        chip(d, cx, cy, s, fnt, alpha=aa)
        prev_right = x + ws[i]
        x += ws[i] + 60

def sc_cards(img, d, sc, ms, D):
    """Two-column cards (title + lines), revealed per paragraph window."""
    win = para_windows(ms, D)
    _hdr(d, sc, D)
    cols = sc.get("data", {}).get("cols", [])
    f_t = font(FONT_B, 32); f_l = font(FONT_R, 26)
    ncol = len(cols)
    cw = (W - 240 - 60 * (ncol - 1)) // ncol
    for ci, col in enumerate(cols):
        wdw = win[ci] if ci < len(win) else (D * 0.5, D)
        aa = prog(wdw[0] + 0.3, wdw[0] + 1.6)
        x0 = 120 + ci * (cw + 60)
        rrect(d, (x0, 260, x0 + cw, H - 220), 14, (16, 24, 36), outline=(70, 92, 118), alpha=aa)
        text(d, (x0 + 30, 300), col["title"], f_t, alpha=aa, col_fg=ACC_RGB)
        y = 370
        for ln in col.get("lines", []):
            text(d, (x0 + 30, y), ln, f_l, alpha=aa, col_fg=MUT_RGB)
            y += 44

def sc_table_gen(img, d, sc, ms, D):
    """Table with headers + rows, revealed per paragraph window."""
    win = para_windows(ms, D)
    _hdr(d, sc, D)
    data = sc.get("data", {})
    heads = data.get("headers", []); rows = data.get("rows", [])
    f_h = font(FONT_B, 30); f_c = font(FONT_R, 28)
    ncol = len(heads)
    cw = (W - 240) // ncol
    y = 260
    aa = prog(win[0][0] + 0.3, win[0][0] + 1.6)
    for j, h in enumerate(heads):
        x0 = 120 + j * cw
        rrect(d, (x0 + 6, y, x0 + cw - 6, y + 56), 10, (18, 34, 52), outline=ACC, alpha=aa)
        text(d, (x0 + 24, y + 14), h, f_h, alpha=aa, col_fg=ACC_RGB)
    y += 76
    for ri, row in enumerate(rows):
        wdw = win[ri + 1] if ri + 1 < len(win) else (D * 0.5, D)
        aa = prog(wdw[0] + 0.3, wdw[0] + 1.6)
        for j, cell in enumerate(row):
            x0 = 120 + j * cw
            text(d, (x0 + 24, y + 8), str(cell), f_c, alpha=aa)
        y += 64

def sc_summary_gen(img, d, sc, ms, D):
    win = para_windows(ms, D)
    _hdr(d, sc, D)
    items = sc.get("data", {}).get("points", [])
    f_it = font(FONT_R, 32)
    for i, s in enumerate(items):
        wdw = win[i] if i < len(win) else (D * 0.5, D)
        a = prog(wdw[0] + 0.3, wdw[0] + 1.6)
        y = 260 + i * 110
        d.ellipse((170, y - 6, 182, y + 6), fill=fade_col(BG_RGB, ACC_RGB, a))
        text(d, (220, y - 20), s, f_it, alpha=a)

SCENE_FN = {
    "agenda_card": sc_agenda, "axis_zones": sc_axis, "table_types": sc_table,
    "chat_log": sc_chat, "lake_ocean": sc_lake, "etl_chain": sc_etl,
    "transform_tree": sc_tree, "agg_integration": sc_agg,
    "lifecycle": sc_lifecycle, "summary_card": sc_summary,
    # generic, data-driven (episodes 02+)
    "bullets": sc_bullets, "chain": sc_chain, "cards": sc_cards,
    "table": sc_table_gen, "summary": sc_summary_gen,
}

SCENES = json.load(open(f"{C}/script.json", encoding="utf-8"))["scenes"]


def render_scene(idx, sc, ms):
    D = ms["duration"]
    n_frames = max(1, round(D * FPS))
    out = f"{R}/scene_{idx:02d}_{sc['id']}.mp4"
    if os.path.exists(out + ".done"):
        print(f"skip {out}"); return out
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", ms["wav"],
           "-vf", "format=nv12,hwupload",
           "-c:v", "h264_vaapi", "-vaapi_device", "/dev/dri/renderD128",
           "-global_quality", "20",
           "-g", "50", "-keyint_min", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
           "-shortest", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    sc["_idx"] = idx
    fn = SCENE_FN[sc["visual"]]
    for i in range(n_frames):
        t = i / FPS
        CUR[0] = t
        img = Image.new("RGB", (W, H), BG_RGB)
        d = ImageDraw.Draw(img)
        fn(img, d, sc, ms, D)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode()
    p.wait()
    if p.returncode != 0:
        raise RuntimeError(f"{out}: {err[-800:]}")
    open(out + ".done", "w").close()
    print(f"done {out} ({D:.1f}s)")
    return out


def render_outro():
    """New outro card in the original style: recap of condensed topics."""
    out_img = f"{R}/outro.png"
    img = Image.new("RGB", (W, H), BG_RGB)
    d = ImageDraw.Draw(img)
    text(d, (150, 160), "Что разобрали в этом выпуске", font(FONT_B, 48), col_fg=ACC_RGB)
    rule(d, 150, W - 150, 240, wdt=3)
    # per-episode recap: agenda items of this episode (no hardcoded ep01 list)
    lead = next((s for s in SCENES if s["visual"] == "agenda_card"), None)
    items = lead["items"] if lead else [s["header"] for s in SCENES[1:]]
    n = len(items)
    y0 = 320; step = min(76, (H - 480) // max(n, 1))
    # item font shrinks with the step so dense recaps never overlap
    f_it = font(FONT_R, min(34, max(18, int(step * 0.82))))
    for i, s in enumerate(items):
        y = y0 + i * step
        d.ellipse((170, y - 6, 182, y + 6), fill=ACC_RGB)
        text(d, (215, y - int(step * 0.42)), s, f_it)
    text(d, (150, H - 90), "Видео обработано с помощью ИИ:", font(FONT_R, 20), col_fg=(0x9A, 0xA8, 0xB6))
    text(d, (620, H - 90), STYLE["cards"]["footer_url"], font(FONT_R, 20), col_fg=(0x79, 0xC0, 0xFF))
    img.save(out_img)
    out = f"{R}/outro.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", out_img,
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                    "-t", "12", "-vf", "format=nv12,hwupload",
                    "-c:v", "h264_vaapi", "-vaapi_device", "/dev/dri/renderD128",
                    "-global_quality", "20", "-g", "50",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
                    "-ac", "2", "-shortest", out], check=True)
    print(f"done {out}")
    return out


def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    meta = json.load(open(f"{C}/narration_meta.json", encoding="utf-8"))
    by_id = {m["id"]: m for m in meta["scenes"]}
    parts = [f"{E}/render/intro.mp4"]   # SAME intro card as the original episode
    for idx, sc in enumerate(script["scenes"], start=1):
        ms = dict(by_id[sc["id"]]); ms["duration"] = by_id[sc["id"]]["duration"]
        parts.append(render_scene(idx, sc, ms))
    parts.append(render_outro())
    lst = f"{R}/concat.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    final = f"{R}/final.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", lst, "-c", "copy", "-movflags", "+faststart", final], check=True)
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=noprint_wrappers=1:nokey=1", final],
                       capture_output=True, text=True)
    print(f"FINAL: {final} duration={p.stdout.strip()}s")


if __name__ == "__main__":
    main()
