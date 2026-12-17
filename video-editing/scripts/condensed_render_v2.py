#!/usr/bin/env python3
"""
condensed_render_v2.py -- Workbench-style condensed renderer (docs/STYLE_V2.md).

Same inputs as condensed_render.py (script.json + narration_meta.json, cloned
voice wavs), but a completely different visual language: alternating light /
dark scenes, Manrope grotesque, red/coral accent, animated progress bar in the
header, typewriter titles, staggered row reveals, hard cuts.

Reads  episodes/<ep>/work/condensed/script.json + narration_meta.json
Writes episodes/<ep>/render_condensed_v2/scene_*.mp4, intro.mp4, outro.mp4, final.mp4
"""
import json, math, os, random, re, subprocess

from PIL import Image, ImageDraw, ImageFont

V = "/media/timoti/Storage/Work/vidproj"
EP = os.environ.get("VIDPROJ_EPISODE", "01-etl")
E = f"{V}/episodes/{EP}"
C = os.path.abspath(os.environ.get("CONDENSED_DIR", f"{E}/work/condensed"))
R = os.path.abspath(os.environ.get("RENDER_DIR", f"{E}/render_condensed_v2"))
os.makedirs(R, exist_ok=True)

W, H, FPS = 1920, 1080, 30
ML = MR = 112
LEAD = 0.35  # с: анимация стартует чуть раньше голоса

STYLE = json.load(open(f"{V}/style.json", encoding="utf-8"))
FOOTER_URL = STYLE.get("cards", {}).get("footer_url", "")

EP_TAG = {"01-etl": "ETL", "02-formats": "форматы", "03-metadata": "метаданные",
          "04-docs": "документы", "05-architecture": "архитектура",
          "06-load": "загрузка", "07-streaming": "стриминг", "08-vm": "виртуалки",
          "09-mongodb": "MongoDB", "10-mongodb": "MongoDB", "11-sql-mongo": "SQL и MongoDB",
          "12-spark-rdd": "Spark RDD", "13-databricks": "Databricks"}.get(EP, EP)
EP_TITLE = {"01-etl": "ETL: от хаоса к порядку"}.get(EP, f"LearnToCode · {EP}")

# ---------------------------------------------------------------- палитра
LIGHT = dict(bg=(0xEA, 0xEB, 0xF0), fg=(0x13, 0x17, 0x1D), mut=(0x59, 0x63, 0x6F),
             acc=(0xC7, 0x3B, 0x19), blue=(0x1F, 0x6E, 0x9F), line=(0xC9, 0xCC, 0xD6))
DARK = dict(bg=(0x13, 0x17, 0x1D), fg=(0xF0, 0xF4, 0xFA), mut=(0x8B, 0x96, 0xA5),
            acc=(0xF0, 0x61, 0x40), blue=(0x64, 0xB5, 0xE6), line=(0x26, 0x2C, 0x35))

_F = {}
def font(kind, size):
    k = (kind, size)
    if k not in _F:
        _F[k] = ImageFont.truetype(f"{V}/fonts/Manrope-{ {'bold':'Bold','semi':'Semibold','reg':'Regular','med':'Medium'}[kind] }.ttf", size)
    return _F[k]

def clamp01(x): return max(0.0, min(1.0, x))
def ease_out(p):
    p = clamp01(p); return 1 - (1 - p) ** 3
def ease(p):
    p = clamp01(p); return p * p * (3 - 2 * p)
def mix(a, b, f):
    return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))

def reveal(t, t0, dur=0.5):
    return ease_out((t - t0) / dur)

# ---------------------------------------------------------------- рисование
def txt(d, th, xy, s, fnt, col, alpha=1.0, anchor="la"):
    if alpha <= 0.01:
        return
    d.text(xy, s, font=fnt, fill=mix(th["bg"], col, alpha), anchor=anchor)

def rule(d, th, x0, x1, y, p=1.0, col=None, h=3):
    """линия слева направо; p -- прогресс роста"""
    if p <= 0.01:
        return
    x = x0 + int((x1 - x0) * clamp01(p))
    d.rectangle((x0, y, x, y + h), fill=mix(th["bg"], col or th["line"], 1.0))

def header(d, th, label, meta, t, D):
    d.rectangle((ML, 76, ML + 28, 92), fill=th["acc"])
    txt(d, th, (ML + 44, 70), label, font("bold", 30), th["fg"])
    txt(d, th, (W - MR, 74), meta, font("reg", 28), th["mut"], anchor="ra")
    d.rectangle((ML, 117, W - MR, 120), fill=th["line"])
    fw = int((W - ML - MR) * clamp01(t / D))
    if fw > 0:
        d.rectangle((ML, 116, ML + fw, 121), fill=th["acc"])

def title(d, th, s, t):
    """заголовок «машинописью» за 0.9 с"""
    shown = s if t >= 1.0 else s[:int(len(s) * clamp01((t - 0.1) / 0.9))]
    d.text((ML, 168), shown, font=font("bold", 96), fill=th["fg"])

def caption(d, th, s, t, t0=0.8):
    a = reveal(t, t0, 0.8)
    txt(d, th, (ML, 830), s, font("reg", 30), th["mut"], a)

def para_windows(meta_scene, D):
    offs = meta_scene["para_offsets"]
    win = []
    for i in range(len(offs)):
        t0 = max(0.0, offs[i] - LEAD)
        t1 = offs[i + 1] if i + 1 < len(offs) else D
        win.append((t0, t1))
    return win

# ---------------------------------------------------------------- сцены
def _agenda_positions(items, para):
    """Доли [0..1] внутри оглавления: где в тексте голоса начинается
    каждое предложение-пункт. Матчинг по пересечению слов, пропуски
    интерполируются, монотонность гарантируется."""
    sents = [x for x in re.split(r"(?<=[.!?…])\s+", para.strip()) if x]
    if not sents or not items:
        return [i / max(len(items), 1) for i in range(len(items))]
    spans, cur = [], 0
    for s in sents:
        spans.append((cur, cur + len(s)))
        cur += len(s) + 1
    total = float(cur) or 1.0

    def words(t):
        return set(w for w in re.split(r"[^A-Za-zА-Яа-яЁё0-9]+", t.lower()) if len(w) > 2)

    used, pos = set(), []
    for it in items:
        iw = words(it)
        best, bestsc = None, -1.0
        for si, s in enumerate(sents):
            if si in used:
                continue
            sc_ = len(iw & words(s)) / max(1, len(iw))
            if sc_ > bestsc:
                bestsc, best = sc_, si
        if best is None or bestsc < 0.34:
            pos.append(None)
        else:
            used.add(best)
            pos.append(spans[best][0] / total)
    last = 0.0
    for i, p in enumerate(pos):
        if p is None:
            nxt = next((q for q in pos[i + 1:] if q is not None), None)
            p = last if nxt is None else (last + nxt) / 2
        p = max(p, last)
        pos[i] = p
        last = p
    return pos


def sc_agenda(img, d, sc, win, D, t, th):
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    items = sc["items"]
    n = len(items)
    e0, e1 = win[1] if len(win) > 1 else (D * 0.15, D * 0.6)
    span = max(e1 - e0, 4.0)
    # синхронизация с голосом: пункт появляется, когда голос читает его
    # предложение; позиция пропорциональна числу символов предложений,
    # а не равномерная сетка (иначе экран убегает вперёд голоса)
    para = sc["paras"][1] if len(sc.get("paras", [])) > 1 else ""
    pos = _agenda_positions(items, para)
    y0 = 310
    two_col = n > 8
    ncol = 2 if two_col else 1
    per = math.ceil(n / ncol)
    step = min(52, (770 - y0) / per)
    f_it = font("reg", min(34, max(24, int(step * 0.62))))
    colw = (W - 2 * ML - 80) // 2 if two_col else W - 2 * ML
    for i, item in enumerate(items):
        t_i = e0 + span * pos[i]
        a = reveal(t, t_i, 0.5)
        ci, ri = divmod(i, per)
        x = ML + ci * (colw + 80)
        y = y0 + ri * step
        dy = int(12 * (1 - a))
        if a > 0.01:
            d.rectangle((x, y + 10 + dy, x + 12, y + 22 + dy), fill=mix(th["bg"], th["acc"], a))
            txt(d, th, (x + 36, y + dy), item, f_it, th["fg"], a)
        if ri < per - 1 and (ci == 0 or i + 1 < n):
            rule(d, th, x, x + colw, y + step - 8, p=clamp01((t - t_i) / 0.4), h=2)
    if len(win) > 2:
        a2 = reveal(t, win[2][0], 1.0)
        closing = sc.get("closing", "")
        f_c = font("reg", 30)
        avail = W - 2 * ML
        if d.textlength(closing, font=f_c) > avail:
            words = closing.split(); mid = len(words) // 2
            l1, l2 = " ".join(words[:mid]), " ".join(words[mid:])
            txt(d, th, (ML, 830), l1, f_c, th["mut"], a2)
            txt(d, th, (ML, 872), l2, f_c, th["mut"], a2)
        else:
            txt(d, th, (ML, 830), closing, f_c, th["mut"], a2)

def sc_rows(img, d, sc, win, D, t, th):
    """bullets: строки title+sub с разделителями + бегущий маркер активного пункта"""
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    items = sc.get("data", {}).get("items", [])
    n = len(items)
    y0, y1 = 320, 800
    step = (y1 - y0) / max(n, 1)
    for i, it in enumerate(items):
        t0 = win[i][0] + 0.3 if i < len(win) else D * 0.5
        a = reveal(t, t0, 0.5)
        y = y0 + i * step
        dy = int(12 * (1 - a))
        if a > 0.01:
            d.rectangle((ML - 30, y + dy + 12, ML - 18, y + dy + 24), fill=mix(th["bg"], th["acc"], a))
            txt(d, th, (ML, y + dy), it["title"], font("bold", 40), th["fg"], a)
            if it.get("sub"):
                txt(d, th, (ML, y + 56 + dy), it["sub"], font("reg", 30), th["mut"], a)
        rule(d, th, ML, W - MR, y + step - 18, p=clamp01((t - t0) / 0.4), h=2)
    # маркер плавно переезжает к пункту, который читает голос
    if win and items:
        times = [win[i][0] if i < len(win) else win[-1][0] + 0.5 * i for i in range(n)]
        ys = [y0 + i * step for i in range(n)]
        my = _active_y(times, ys, t)
        am = reveal(t, win[0][0], 0.5)
        if am > 0.01 and my is not None:
            d.rounded_rectangle((ML - 40, my - 4, ML - 28, my + 46), radius=5,
                                fill=mix(th["bg"], th["acc"], am))


def sc_table(img, d, sc, win, D, t, th):
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    data = sc.get("data", {})
    heads = data.get("headers", [])
    rows = data.get("rows", [])
    ncol = max(len(heads), 1)
    cw = (W - 2 * ML) // ncol
    y = 320
    a = reveal(t, win[0][0] + 0.3, 0.6)
    for j, h in enumerate(heads):
        txt(d, th, (ML + j * cw, y), h, font("bold", 32), th["fg"], a)
    rule(d, th, ML, W - MR, y + 52, p=a, h=3)
    y += 76
    # подсветка активной строки (движется вместе с голосом)
    if rows:
        rtimes = [win[ri + 1][0] + 0.3 if ri + 1 < len(win) else D * 0.5 for ri in range(len(rows))]
        rys = [y + ri * 92 for ri in range(len(rows))]
        ry = _active_y(rtimes, rys, t)
        ar = reveal(t, rtimes[0], 0.5)
        if ar > 0.01 and ry is not None:
            d.rounded_rectangle((ML - 20, ry - 10, W - MR + 20, ry + 62), radius=12,
                                fill=mix(th["bg"], th["acc"], 0.08 * ar))
    for ri, row in enumerate(rows):
        t0 = win[ri + 1][0] + 0.3 if ri + 1 < len(win) else D * 0.5
        a = reveal(t, t0, 0.5)
        dy = int(12 * (1 - a))
        for j, cell in enumerate(row):
            col = th["fg"] if j == 0 else (th["blue"] if j == 1 else th["acc"])
            fnt = font("bold", 32) if j == 0 else font("reg", 32)
            txt(d, th, (ML + j * cw, y + dy), str(cell), fnt, col, a)
        rule(d, th, ML, W - MR, y + 62, p=clamp01((t - t0) / 0.4), h=2)
        y += 92


def sc_cards(img, d, sc, win, D, t, th):
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    cols = sc.get("data", {}).get("cols", [])
    ncol = max(len(cols), 1)
    colw = (W - 2 * ML - 80 * (ncol - 1)) // ncol
    frags = _sentence_times(sc.get("paras", []), _CUR[1], D)
    for ci, col in enumerate(cols):
        # время появления колонки: по слову-подсказке, если задано (col.cue)
        tc = _cue_pos(frags, col["cue"]) if col.get("cue") else None
        t0 = tc if tc is not None else (win[ci][0] + 0.3 if ci < len(win) else D * 0.5)
        a = reveal(t, t0, 0.6)
        x0 = ML + ci * (colw + 80)
        dy = int(12 * (1 - a))
        txt(d, th, (x0, 330 + dy), col["title"], font("bold", 40), th["fg"], a)
        lines = col.get("lines", [])
        big = bool(lines) and len(lines[0]) <= 12
        if big:
            txt(d, th, (x0, 400 + dy), lines[0], font("bold", 96), th["acc"], a)
            y = 560
            rest = lines[1:]
        else:
            y = 410
            rest = lines
        for ln in rest:
            txt(d, th, (x0, y + dy), ln, font("reg", 30), th["mut"], a)
            y += 48
        # иллюстрация/схема в нижней части колонки
        illu = col.get("illu")
        diagram = col.get("diagram")
        if illu:
            _draw_illu(illu, d, th, x0, y + 22, colw, 250, t, t0, a)
        elif diagram:
            _draw_diagram(diagram, d, th, x0, y + 30, colw, 240, t, t0, a)
        if ci < ncol - 1:
            vx = x0 + colw + 40
            d.rectangle((vx, 330, vx + 3, 330 + int(500 * a)), fill=th["line"])

def _sentence_times(paras, offs, D):
    """(start, end, текст) каждого предложения во времени сцены:
    абзац маппится в своё окно [offs[i], offs[i+1] или D), предложения
    внутри абзаца — пропорционально длине."""
    out = []
    for i, para in enumerate(paras):
        t0 = offs[i]
        t1 = offs[i + 1] if i + 1 < len(offs) else D
        sents = [x for x in re.split(r"(?<=[.!?…])\s+", para.strip()) if x]
        if not sents:
            continue
        total = sum(len(x) for x in sents)
        cur = t0
        for s in sents:
            dur = (t1 - t0) * len(s) / total
            # перечислительные предложения дробим на фрагменты по тире/двоеточию:
            # каждый шаг цепочки/пункта получает своё время внутри фразы
            # режем по разделителям, сохраняя смещения
            frags = []
            start = 0
            for m in re.finditer(r"[—–:]", s):
                frags.append((start, m.start(), s[start:m.start()]))
                start = m.end()
            frags.append((start, len(s), s[start:]))
            if len(frags) <= 1:
                out.append((cur, cur + dur, s))
            else:
                for a, b, ftxt in frags:
                    fs = cur + dur * a / max(1, len(s))
                    fe = cur + dur * b / max(1, len(s))
                    if ftxt.strip():
                        out.append((fs, fe, ftxt))
            cur += dur
    return out


def _cue_pos(frags, cues, min_t=0.0):
    """Самое раннее место в речи (с), где звучит любой из cues (строка/список),
    с точностью до символа внутри фрагмента. None — не нашли."""
    if isinstance(cues, str):
        cues = [cues]
    best = None
    for cue in cues:
        c = cue.lower()
        for a, b, s in frags:
            low = s.lower()
            idx = low.find(c)
            while idx >= 0:
                tt = a + (b - a) * idx / max(1, len(s))
                if tt >= min_t - 0.05 and (best is None or tt < best):
                    best = tt
                idx = low.find(c, idx + 1)
    return best


def _active_y(times, ys, t):
    """Плавная y-координата «активного» пункта по временам появления."""
    if not times:
        return None
    if t <= times[0]:
        return ys[0]
    for i in range(len(times) - 1):
        if times[i] <= t < times[i + 1]:
            p = ease(clamp01((t - times[i]) / max(0.3, times[i + 1] - times[i])))
            return ys[i] + (ys[i + 1] - ys[i]) * p
    return ys[-1]


def _chain_times(sc, win, D, offs):
    """Время появления каждого шага цепочки: матчинг шага к предложению
    речи (как в оглавлении). Если заданы data.cues — привязка к моменту,
    когда голос произносит слово-подсказку (точно, внутри абзаца).
    Если шагов <= абзацев — привязка к окнам абзацев; иначе — по
    предложениям во всём тексте сцены."""
    steps = sc.get("data", {}).get("steps", [])
    n = len(steps)
    if n == 0:
        return []
    cues = sc.get("data", {}).get("cues")
    if cues:
        frags = _sentence_times(sc.get("paras", []), offs, D)
        out, last = [], 0.0
        for i in range(n):
            c = cues[i] if i < len(cues) else None
            tc = _cue_pos(frags, c, last) if c else None
            if tc is None:
                tc = (out[-1] + 1.0) if out else win[0][0] + 0.3
            tc = max(tc, last)
            out.append(tc)
            last = tc
        return out
    if n <= len(win):
        return [win[i][0] + 0.3 if i < len(win) else D * 0.5 for i in range(n)]
    sents = _sentence_times(sc.get("paras", []), offs, D)
    if not sents:
        return [D * 0.5] * n

    def words(t):
        return set(w for w in re.split(r"[^A-Za-zА-Яа-яЁё0-9]+", t.lower()) if len(w) > 2)

    sw = [words(s) for s in steps]
    times, used, last = [], set(), -1.0
    for i in range(n):
        best, bestsc = None, -1.0
        for si, (a, b, txt_) in enumerate(sents):
            if si in used:
                continue
            sc_ = len(sw[i] & words(txt_)) / max(1, len(sw[i]))
            if sc_ > bestsc:
                bestsc, best = sc_, si
        if best is None or bestsc < 0.34:
            times.append(None)
        else:
            used.add(best)
            times.append(sents[best][0])
    for i in range(n):
        if times[i] is None:
            nxt = next((q for q in times[i + 1:] if q is not None), None)
            times[i] = last if nxt is None else (last + nxt) / 2
        times[i] = max(times[i], last)
        last = times[i]
    return [t_ + 0.3 for t_ in times]


def _gear_poly(cx, cy, r, teeth, ang, inner=0.78):
    pts = []
    for i in range(teeth * 2):
        a = ang + i * math.pi / teeth
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def _draw_chain_icon(kind, d, th, cx, cy, t, t0, a):
    """Анимированные пиктограммы шагов цепочки (extract / transform / load)."""
    if a <= 0.02:
        return
    bg = th["bg"]
    blue = lambda al: mix(bg, th["blue"], al * a)
    acc = lambda al: mix(bg, th["acc"], al * a)
    if kind == "extract":
        bx, bw, by, bh = cx - 108, 62, cy - 26, 62
        d.ellipse((bx, by - 15, bx + bw, by + 11), outline=blue(1.0), width=4)
        d.line([(bx, by - 2), (bx, by + bh - 4)], fill=blue(1.0), width=4)
        d.line([(bx + bw, by - 2), (bx + bw, by + bh - 4)], fill=blue(1.0), width=4)
        d.arc((bx, by + bh - 16, bx + bw, by + bh + 12), 0, 180, fill=blue(1.0), width=4)
        for k in range(5):
            p = ((t - t0) * 0.42 + k / 5.0) % 1.0
            x = bx + bw + 10 + p * 150
            y = cy - 4 - 40 * math.sin(math.pi * p) + (k % 2) * 16
            aa = 1 - p * p
            col = acc(aa) if k % 2 else blue(aa)
            d.rounded_rectangle((x, y - 9, x + 22, y + 9), radius=4, fill=col)
    elif kind == "transform":
        ang = t * 1.1
        d.polygon(_gear_poly(cx - 24, cy, 46, 8, ang), fill=blue(1.0))
        d.ellipse((cx - 24 - 14, cy - 14, cx - 24 + 14, cy + 14), fill=bg)
        d.polygon(_gear_poly(cx + 50, cy + 30, 28, 6, -ang * 1.3 + 0.3), fill=acc(1.0))
        d.ellipse((cx + 50 - 8, cy + 30 - 8, cx + 50 + 8, cy + 30 + 8), fill=bg)
    elif kind == "load":
        bw, bh = 118, 74
        bx = cx - bw / 2
        by = cy - bh / 2 + 14
        d.rounded_rectangle((bx, by, bx + bw, by + bh), radius=12, outline=blue(1.0), width=4)
        d.line([(bx + 6, by + bh // 2), (bx + bw - 6, by + bh // 2)], fill=blue(0.9), width=3)
        d.line([(bx + bw // 2, by + 6), (bx + bw // 2, by + bh - 6)], fill=blue(0.9), width=3)
        p = ((t - t0) * 0.7) % 1.0
        ay = by - 78 + p * 52
        d.line([(cx, ay - 22), (cx, ay)], fill=acc(1.0), width=5)
        d.polygon([(cx, ay + 12), (cx - 11, ay - 4), (cx + 11, ay - 4)], fill=acc(1.0))
        for k in range(4):
            cx0 = bx + (k % 2) * bw / 2 + 12
            cy0 = by + (k // 2) * bh / 2 + 12
            frac = ((t - t0) * 0.6 - k * 0.35) % 4.0
            aa = clamp01(1 - abs(frac - 0.6))
            if aa > 0.02:
                d.rounded_rectangle((cx0, cy0, cx0 + bw / 2 - 24, cy0 + bh / 2 - 24),
                                    radius=6, fill=acc(aa * 0.8))


_R = random.Random(20261217)
_OCEAN = []
for _i in range(96):
    _k = _R.choice(["rect", "rect", "dot", "line"])
    _OCEAN.append((_k, _R.random(), _R.random(), _R.uniform(0.55, 1.0),
                   _R.uniform(0, 6.28), _R.uniform(0.5, 1.3)))
_SWAMP = []
for _i in range(14):
    _SWAMP.append((_R.uniform(0.05, 0.95), _R.uniform(0.45, 0.95),
                   _R.uniform(0.18, 0.42), _R.uniform(0.10, 0.24), _R.uniform(0, 6.28)))
_SWAMP_BITS = []
for _i in range(26):
    _SWAMP_BITS.append((_R.uniform(0.08, 0.92), _R.uniform(0.35, 0.9),
                        _R.uniform(14, 30), _R.uniform(6, 12),
                        _R.uniform(-0.9, 0.9), _R.uniform(0, 6.28), _R.random()))


def _draw_illu(kind, d, th, x0, y, w, h, t, t0, a):
    """Иллюстрации для колонок Data Lake: озеро (порядок), океан (свалка),
    болото (распад порядка); анимированы, появляются по мере речи."""
    if a <= 0.02:
        return
    bg = th["bg"]
    if kind == "lake":
        cols, rows = 6, 4
        bw_, bh_, gx, gy = 58, 30, 14, 14
        tw = cols * bw_ + (cols - 1) * gx
        ox = x0 + (w - tw) / 2
        oy = y + 46
        ha = reveal(t, t0 + 0.15, 0.6) * a
        d.line([(ox, oy - 20), (ox + tw * ease(ha), oy - 20)],
               fill=mix(bg, th["blue"], 0.8 * ha), width=4)
        for r_ in range(rows):
            for c_ in range(cols):
                k = r_ * cols + c_
                aa = reveal(t, t0 + 0.35 + 0.05 * k, 0.45) * a
                if aa <= 0.02:
                    continue
                bx = ox + c_ * (bw_ + gx)
                by = oy + r_ * (bh_ + gy)
                dy = int(8 * (1 - aa) + 2 * math.sin(t * 1.3 + k * 0.4))
                col = th["acc"] if (c_ == 2 or (c_ == 4 and r_ in (0, 3))) else th["blue"]
                d.rounded_rectangle((bx, by + dy, bx + bw_, by + bh_ + dy), radius=7,
                                    fill=mix(bg, col, 0.80 * aa))
    elif kind == "ocean":
        for wi in range(2):
            pts = []
            for xx in range(0, int(w) + 1, 16):
                yy = y + h - 34 - wi * 22 + 12 * math.sin(xx * 0.028 + t * (1.4 + 0.3 * wi) + wi * 2.0)
                pts.append((x0 + xx, yy))
            for i2 in range(len(pts) - 1):
                d.line([pts[i2], pts[i2 + 1]], fill=mix(bg, th["blue"], 0.55 * a), width=4)
        for k, (kind_, u, v, sz, ph, sp) in enumerate(_OCEAN):
            aa = reveal(t, t0 + 0.4 + 0.025 * k, 0.5) * a
            if aa <= 0.02:
                continue
            px = x0 + 24 + u * (w - 48)
            py = y + 50 + v * (h - 110) + 4 * math.sin(t * 1.1 * sp + ph)
            if kind_ == "rect":
                rw = 18 + 26 * sz
                rh = 8 + 10 * sz
                col = (th["blue"], th["acc"], th["mut"])[k % 3]
                d.rounded_rectangle((px - rw / 2, py - rh / 2, px + rw / 2, py + rh / 2),
                                    radius=3, fill=mix(bg, col, 0.75 * aa))
            elif kind_ == "dot":
                rr = 3 + 5 * sz
                col = (th["acc"], th["blue"])[k % 2]
                d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=mix(bg, col, 0.8 * aa))
            else:
                d.line([(px - 12, py), (px + 12, py + 3 * math.sin(t + k))],
                       fill=mix(bg, th["mut"], 0.7 * aa), width=3)
    elif kind == "swamp":
        for k, (u, v, rw, rh, ph) in enumerate(_SWAMP):
            aa = reveal(t, t0 + 0.2 + 0.04 * k, 0.6) * a
            if aa <= 0.02:
                continue
            px = x0 + u * w
            py = y + v * h + 4 * math.sin(t * 0.7 + ph)
            col = mix(bg, th["fg"], 0.20 * aa) if k % 3 else mix(bg, th["blue"], 0.22 * aa)
            d.ellipse((px - rw * w / 2, py - rh * h / 2, px + rw * w / 2, py + rh * h / 2), fill=col)
        for k, (u, v, rw, rh, ang0, ph, csel) in enumerate(_SWAMP_BITS):
            aa = reveal(t, t0 + 0.5 + 0.02 * k, 0.5) * a
            if aa <= 0.02:
                continue
            px = x0 + 20 + u * (w - 40)
            py = y + 46 + v * (h - 90) + 3 * math.sin(t * 0.9 + ph)
            ang = ang0 + 0.12 * math.sin(t * 0.6 + ph)
            pts = []
            for dx, dy in ((-rw / 2, -rh / 2), (rw / 2, -rh / 2), (rw / 2, rh / 2), (-rw / 2, rh / 2)):
                pts.append((px + dx * math.cos(ang) - dy * math.sin(ang),
                            py + dx * math.sin(ang) + dy * math.cos(ang)))
            col = (th["mut"], th["acc"], th["fg"])[int(csel * 3) % 3]
            d.polygon(pts, fill=mix(bg, col, 0.65 * aa))
        for k in range(5):
            p = ((t - t0) * 0.35 + k / 5.0) % 1.0
            px = x0 + w * (0.2 + 0.16 * k)
            py = y + h - 30 - p * 110
            aa = a * (1 - p) * 0.8
            rr = 4 + 3 * (1 - p)
            if aa > 0.03:
                d.ellipse((px - rr, py - rr, px + rr, py + rr), outline=mix(bg, th["blue"], aa), width=2)


def _draw_diagram(kind, d, th, x0, y, w, h, t, t0, a):
    """Схемы ETL (трансформация до хранилища) и ELT (трансформация
    внутри хранилища) для колонок сцены ELT."""
    if a <= 0.02:
        return
    bg = th["bg"]
    blue = lambda al: mix(bg, th["blue"], al * a)
    acc = lambda al: mix(bg, th["acc"], al * a)
    f_s = font("reg", 22)
    cy = y + 74
    if kind == "etl":
        sx, tx, dx = x0 + 66, x0 + w // 2 - 8, x0 + w - 66
        # источник (БД)
        d.rounded_rectangle((sx - 46, cy - 40, sx + 46, cy + 40), radius=12, outline=blue(1.0), width=4)
        d.rectangle((sx - 16, cy - 16, sx + 16, cy + 18), outline=blue(0.9), width=3)
        d.ellipse((sx - 16, cy - 24, sx + 16, cy - 8), outline=blue(0.9), width=3)
        txt(d, th, (sx, cy + 56), "источник", f_s, th["mut"], a, anchor="ma")
        # трансформация — шестерёнка
        ang = t * 1.2
        d.polygon(_gear_poly(tx, cy, 40, 8, ang), fill=acc(1.0))
        d.ellipse((tx - 13, cy - 13, tx + 13, cy + 13), fill=bg)
        txt(d, th, (tx, cy + 56), "трансформация", f_s, th["mut"], a, anchor="ma")
        # хранилище — таблица
        d.rounded_rectangle((dx - 46, cy - 40, dx + 46, cy + 40), radius=12, outline=blue(1.0), width=4)
        for r_ in range(3):
            yy = cy - 20 + r_ * 20
            d.line([(dx - 30, yy), (dx + 30, yy)], fill=blue(0.9), width=3)
        d.line([(dx - 12, cy - 28), (dx - 12, cy + 30)], fill=blue(0.9), width=3)
        d.line([(dx + 12, cy - 28), (dx + 12, cy + 30)], fill=blue(0.9), width=3)
        txt(d, th, (dx, cy + 56), "хранилище", f_s, th["mut"], a, anchor="ma")
        for seg in range(2):
            ta = t0 + 0.8 + seg * 1.5
            ap = reveal(t, ta, 0.5)
            if ap <= 0.01:
                continue
            xa = (sx + 46 if seg == 0 else tx + 46) + 10
            xb = (tx - 46 if seg == 0 else dx - 46) - 10
            tip = xa + (xb - xa) * ease(ap)
            d.line([(xa, cy), (tip - 12, cy)], fill=acc(1.0), width=5)
            d.polygon([(tip, cy), (tip - 15, cy - 10), (tip - 15, cy + 10)], fill=acc(1.0))
            if ap >= 0.99:
                p = ((t - ta) * 0.55 + seg * 0.5) % 1.0
                px_ = xa + (xb - xa) * p
                d.ellipse((px_ - 5, cy - 5, px_ + 5, cy + 5), fill=acc(1.0))
    elif kind == "elt":
        sx = x0 + 66
        wx0 = x0 + w - 360
        wx1 = x0 + w - 30
        d.rounded_rectangle((sx - 46, cy - 40, sx + 46, cy + 40), radius=12, outline=blue(1.0), width=4)
        d.rectangle((sx - 16, cy - 16, sx + 16, cy + 18), outline=blue(0.9), width=3)
        d.ellipse((sx - 16, cy - 24, sx + 16, cy - 8), outline=blue(0.9), width=3)
        txt(d, th, (sx, cy + 56), "источник", f_s, th["mut"], a, anchor="ma")
        # хранилище с шестерёнкой внутри
        d.rounded_rectangle((wx0, cy - 72, wx1, cy + 72), radius=14, outline=blue(1.0), width=4)
        gx_ = (wx0 + wx1) // 2
        d.polygon(_gear_poly(gx_, cy, 40, 8, t * 1.2), fill=acc(1.0))
        d.ellipse((gx_ - 13, cy - 13, gx_ + 13, cy + 13), fill=bg)
        txt(d, th, ((wx0 + wx1) // 2, cy + 104), "трансформация внутри хранилища", f_s, th["mut"], a, anchor="ma")
        ta = t0 + 0.8
        ap = reveal(t, ta, 0.5)
        if ap > 0.01:
            xa = sx + 56
            xb = wx0 - 10
            tip = xa + (xb - xa) * ease(ap)
            d.line([(xa, cy), (tip - 12, cy)], fill=acc(1.0), width=5)
            d.polygon([(tip, cy), (tip - 15, cy - 10), (tip - 15, cy + 10)], fill=acc(1.0))
            if ap >= 0.99:
                p = ((t - ta) * 0.55) % 1.0
                px_ = xa + (xb - xa) * p
                d.ellipse((px_ - 5, cy - 5, px_ + 5, cy + 5), fill=acc(1.0))


def sc_chain(img, d, sc, win, D, t, th):
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    data = sc.get("data", {})
    steps = data.get("steps", [])
    n = len(steps)
    icons = data.get("icons", [])
    avail = W - 2 * ML
    arrow_w = 70
    # подбор кегля: сначала 64 (или 56 с иконками), потом меньше
    for size in ((56, 40, 32) if icons else (64, 44, 34)):
        fnt = font("bold", size)
        ws = [d.textlength(s, font=fnt) for s in steps]
        total = sum(ws) + arrow_w * (n - 1)
        if total <= avail:
            break
    xs = []
    x = (W - total) / 2
    for w_ in ws:
        xs.append(x)
        x += w_ + arrow_w
    cy = 640 if icons else 560
    # общая базовая линия: центр прописной буквы «Н» ровно на cy, поэтому
    # все слова и стрелки стоят на одной высоте (без «лесенки» от выносных)
    ref = d.textbbox((0, 0), "Н", font=fnt, anchor="ls")
    base_y = int(round(cy - (ref[1] + ref[3]) / 2))
    times = _chain_times(sc, win, D, _CUR[1])
    for i, s in enumerate(steps):
        t0 = times[i] if i < len(times) else D * 0.5
        a = reveal(t, t0, 0.5)
        dy = int(12 * (1 - a))
        txt(d, th, (xs[i], base_y + dy), s, fnt, th["fg"], a, anchor="ls")
        if icons and i < len(icons):
            _draw_chain_icon(icons[i], d, th, xs[i] + ws[i] / 2, cy - 150, t, t0, a)
    # стрелка появляется только когда видны оба её звена
    for i in range(n - 1):
        ta = max(times[i] if i < len(times) else 0.0,
                 times[i + 1] if i + 1 < len(times) else 0.0)
        ap = reveal(t, ta, 0.45)
        if ap <= 0.01:
            continue
        ax0 = xs[i] + ws[i] + 14
        ax1 = xs[i] + ws[i] + arrow_w - 16
        tip = ax0 + (ax1 - ax0) * ease(ap)
        c = mix(th["bg"], th["acc"], ap)
        if tip - 18 > ax0:
            d.line([(ax0, cy), (tip - 12, cy)], width=5, fill=c)
        d.polygon([(tip, cy), (tip - 16, cy - 10), (tip - 16, cy + 10)], fill=c)

def sc_summary(img, d, sc, win, D, t, th):
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    points = sc.get("data", {}).get("points", [])
    n = len(points)
    y0, y1 = 330, 800
    step = (y1 - y0) / max(n, 1)
    for i, s in enumerate(points):
        t0 = win[i][0] + 0.3 if i < len(win) else D * 0.5
        a = reveal(t, t0, 0.5)
        y = y0 + i * step
        dy = int(12 * (1 - a))
        txt(d, th, (ML, y + dy), f"{i + 1:02d}", font("bold", 40), th["acc"], a)
        txt(d, th, (ML + 90, y + 4 + dy), s, font("reg", 36), th["fg"], a)
        rule(d, th, ML, W - MR, y + step - 16, p=clamp01((t - t0) / 0.4), h=2)
    if win and points:
        times = [win[i][0] if i < len(win) else win[-1][0] + 0.5 * i for i in range(n)]
        ys = [y0 + i * step for i in range(n)]
        my = _active_y(times, ys, t)
        am = reveal(t, win[0][0], 0.5)
        if am > 0.01 and my is not None:
            d.rounded_rectangle((ML - 26, my + 2, ML - 14, my + 44), radius=5,
                                fill=mix(th["bg"], th["acc"], am))

def sc_axis(img, d, sc, win, D, t, th):
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    data = sc.get("data", {})
    left = data.get("left", ["видео", "скриншоты", "свободный текст"])
    mid = data.get("mid", ["JSON", "XML", "логи"])
    right = data.get("right", ["таблицы", "SQL", "типы"])
    ax_y = 470
    x0, x1 = ML + 40, W - MR - 40
    a = reveal(t, 0.6, 1.2)
    reach = x0 + int((x1 - x0) * a)
    d.line([(x0, ax_y), (reach, ax_y)], width=5, fill=th["fg"])
    if reach > x0 + 40:
        d.polygon([(reach, ax_y), (reach - 18, ax_y - 10), (reach - 18, ax_y + 10)], fill=th["fg"])
    a0 = reveal(t, win[0][0] + 1.0, 0.8)
    txt(d, th, (x0, ax_y - 56), "неструктурированные", font("bold", 34), th["mut"], a0)
    txt(d, th, (x1, ax_y - 56), "структурированные", font("bold", 34), th["fg"], a0, anchor="ra")
    a1 = reveal(t, win[1][0] + 0.3, 0.8)
    txt(d, th, ((x0 + x1) // 2, ax_y - 56), "полуструктурированные", font("bold", 34), th["acc"], a1, anchor="ma")
    # примеры: левые слева, центральные по центру, правые справа
    f_c = font("reg", 30)
    for i, s in enumerate(left):
        aa = reveal(t, win[0][0] + 1.5 + i * 0.8, 0.5)
        txt(d, th, (x0, ax_y + 60 + i * 52), s, f_c, th["mut"], aa)
        d.rectangle((x0 - 26, ax_y + 70 + i * 52, x0 - 14, ax_y + 82 + i * 52), fill=mix(th["bg"], th["mut"], aa))
    for i, s in enumerate(mid):
        aa = reveal(t, win[1][0] + 1.0 + i * 0.8, 0.5)
        txt(d, th, ((x0 + x1) // 2, ax_y + 60 + i * 52), s, f_c, th["acc"], aa, anchor="ma")
    for i, s in enumerate(right):
        aa = reveal(t, win[0][0] + 3.0 + i * 0.8, 0.5)
        txt(d, th, (x1, ax_y + 60 + i * 52), s, f_c, th["fg"], aa, anchor="ra")
        d.rectangle((x1 + 14, ax_y + 70 + i * 52, x1 + 26, ax_y + 82 + i * 52), fill=mix(th["bg"], th["fg"], aa))
    caption(d, th, "крайности шкалы тоже данные: их извлекают и кладут в хранилище", t, win[-1][0] if win else 2.0)

SCENE_FN = {
    "agenda_card": sc_agenda, "bullets": sc_rows, "table": sc_table,
    "cards": sc_cards, "chain": sc_chain, "summary": sc_summary,
    "axis_zones": sc_axis,
}

SCENES = json.load(open(f"{C}/script.json", encoding="utf-8"))["scenes"]
_CUR = [None, None]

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
           "-g", str(FPS), "-keyint_min", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
           "-shortest", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    th = DARK if idx % 2 == 1 else LIGHT   # лид тёмный, дальше чередование
    fn = SCENE_FN[sc["visual"]]
    win = para_windows(ms, D)
    _CUR[0] = sc
    _CUR[1] = ms["para_offsets"]
    for i in range(n_frames):
        t = i / FPS
        img = Image.new("RGB", (W, H), th["bg"])
        d = ImageDraw.Draw(img)
        fn(img, d, sc, win, D, t, th)
        try:
            p.stdin.write(img.tobytes())
        except BrokenPipeError:
            # ffmpeg умер: печатаем его stderr для диагностики
            try:
                p.wait(timeout=5)
            except Exception:
                pass
            raise RuntimeError(f"{out}: ffmpeg died at frame {i}: "
                               f"{p.stderr.read().decode()[-600:]}")
    p.stdin.close()
    err = p.stderr.read().decode()
    p.wait()
    if p.returncode != 0:
        raise RuntimeError(f"{out}: {err[-800:]}")
    open(out + ".done", "w").close()
    print(f"done {out} ({D:.1f}s)")
    return out

def _card_mp4(path, draw_fn, dur):
    out = path + ".mp4"
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo",
           "-vf", "format=nv12,hwupload",
           "-c:v", "h264_vaapi", "-vaapi_device", "/dev/dri/renderD128",
           "-global_quality", "20", "-g", str(FPS),
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
           "-t", str(dur), out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    th = DARK
    n = round(dur * FPS)
    for i in range(n):
        t = i / FPS
        img = Image.new("RGB", (W, H), th["bg"])
        d = ImageDraw.Draw(img)
        draw_fn(img, d, t, dur, th)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode()
    p.wait()
    if p.returncode != 0:
        raise RuntimeError(f"{out}: {err[-800:]}")
    print(f"done {out}")
    return out

def draw_intro(img, d, t, dur, th):
    header(d, th, "LearnToCode", "выпуск 01", t, dur)
    title(d, th, EP_TITLE, t)
    a = reveal(t, 1.2, 0.8)
    txt(d, th, (ML, 320), "короткий пересказ лекции: одно видео — одна мысль", font("reg", 36), th["mut"], a)
    caption(d, th, "видео обработано с помощью ИИ", t, 1.6)

def draw_outro(img, d, t, dur, th):
    a1 = reveal(t, 0.2, 0.7)
    txt(d, th, (ML, 300), "Спасибо за просмотр.", font("bold", 96), th["fg"], a1)
    a2 = reveal(t, 0.7, 0.7)
    txt(d, th, (ML, 420), "Данные превращаются в ценность.", font("bold", 96), th["acc"], a2)
    a3 = reveal(t, 1.4, 0.7)
    txt(d, th, (ML, 580), "Следующий выпуск — уже скоро.", font("reg", 40), th["fg"], a3)
    a4 = reveal(t, 2.0, 0.7)
    txt(d, th, (ML, 830), f"Видео обработано с помощью ИИ: {FOOTER_URL}", font("reg", 28), th["mut"], a4)

def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    # мету берём из самого свежего источника: TTS пишет в tts/full_*/,
    # корневая narration_meta.json может устареть (длительности не совпадут
    # с wav -> ffmpeg умрёт по -shortest и мы получим BrokenPipe)
    import glob as _glob
    cands = [f"{C}/narration_meta.json"] + _glob.glob(f"{C}/tts/full_*/narration_meta.json")
    # NARRATION_META принудительно фиксирует голос/мету (иначе берётся самая свежая)
    meta_path = os.environ.get("NARRATION_META") or max(cands, key=os.path.getmtime)
    print(f"narration meta: {meta_path}")
    meta = json.load(open(meta_path, encoding="utf-8"))
    by_id = {m["id"]: m for m in meta["scenes"]}
    parts = []
    intro = f"{R}/intro.mp4"
    if not os.path.exists(intro + ".done"):
        parts.append(_card_mp4(f"{R}/intro", draw_intro, 4.5))
        open(intro + ".done", "w").close()
    else:
        parts.append(intro)
    for idx, sc in enumerate(script["scenes"], start=1):
        ms = dict(by_id[sc["id"]])
        parts.append(render_scene(idx, sc, ms))
    outro = f"{R}/outro.mp4"
    if not os.path.exists(outro + ".done"):
        parts.append(_card_mp4(f"{R}/outro", draw_outro, 9.0))
        open(outro + ".done", "w").close()
    else:
        parts.append(outro)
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