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
import json, math, os, re, subprocess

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
    """bullets: строки title+sub с разделителями"""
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
            txt(d, th, (ML, y + dy), it["title"], font("bold", 40), th["fg"], a)
            if it.get("sub"):
                txt(d, th, (ML, y + 56 + dy), it["sub"], font("reg", 30), th["mut"], a)
        rule(d, th, ML, W - MR, y + step - 18, p=clamp01((t - t0) / 0.4), h=2)

def sc_table(img, d, sc, win, D, t, th):
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    data = sc.get("data", {})
    heads = data.get("headers", []); rows = data.get("rows", [])
    ncol = max(len(heads), 1)
    cw = (W - 2 * ML) // ncol
    y = 320
    a = reveal(t, win[0][0] + 0.3, 0.6)
    for j, h in enumerate(heads):
        txt(d, th, (ML + j * cw, y), h, font("bold", 32), th["fg"], a)
    rule(d, th, ML, W - MR, y + 52, p=a, h=3)
    y += 76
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
    for ci, col in enumerate(cols):
        t0 = win[ci][0] + 0.3 if ci < len(win) else D * 0.5
        a = reveal(t, t0, 0.6)
        x0 = ML + ci * (colw + 80)
        dy = int(12 * (1 - a))
        txt(d, th, (x0, 330 + dy), col["title"], font("bold", 40), th["fg"], a)
        lines = col.get("lines", [])
        if lines and len(lines[0]) <= 12:
            txt(d, th, (x0, 400 + dy), lines[0], font("bold", 96), th["acc"], a)
            y = 560
        else:
            y = 410
        for ln in lines[1:] if lines and len(lines[0]) <= 12 else lines:
            txt(d, th, (x0, y + dy), ln, font("reg", 30), th["mut"], a)
            y += 48
        if ci < ncol - 1:
            vx = x0 + colw + 40
            d.rectangle((vx, 330, vx + 3, 330 + int(430 * a)), fill=th["line"])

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


def _chain_times(sc, win, D, offs):
    """Время появления каждого шага цепочки: матчинг шага к предложению
    речи (как в оглавлении). Если шагов <= абзацев — привязка к окнам
    абзацев; иначе — по предложениям во всём тексте сцены."""
    steps = sc.get("data", {}).get("steps", [])
    n = len(steps)
    if n == 0:
        return []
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


def sc_chain(img, d, sc, win, D, t, th):
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    steps = sc.get("data", {}).get("steps", [])
    n = len(steps)
    avail = W - 2 * ML
    arrow_w = 70
    # подбор кегля: сначала 64, потом 44; если всё равно не влезает — 34
    for size in (64, 44, 34):
        fnt = font("bold", size)
        ws = [d.textlength(s, font=fnt) for s in steps]
        total = sum(ws) + arrow_w * (n - 1)
        if total <= avail:
            break
    x = (W - total) / 2
    cy = 560
    times = _chain_times(sc, win, D, _CUR[1])
    for i, s in enumerate(steps):
        t0 = times[i] if i < len(times) else D * 0.5
        a = reveal(t, t0, 0.5)
        dy = int(12 * (1 - a))
        txt(d, th, (x, cy + dy), s, fnt, th["fg"], a)
        # стрелка ровно по вертикальному центру текста (bbox), а не по cy+size//2
        bb = d.textbbox((x, cy + dy), s, font=fnt)
        acy = (bb[1] + bb[3]) // 2
        if i < n - 1 and a > 0.5:
            ax0 = x + ws[i] + 14
            ax1 = ax0 + arrow_w - 28
            aa = reveal(t, t0 + 0.3, 0.4)
            c = mix(th["bg"], th["acc"], aa)
            d.line([(ax0, acy), (ax1, acy)], width=5, fill=c)
            d.polygon([(ax1, acy), (ax1 - 16, acy - 10), (ax1 - 16, acy + 10)], fill=c)
        x += ws[i] + arrow_w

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