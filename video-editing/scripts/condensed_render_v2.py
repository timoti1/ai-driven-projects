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
EP_ID = os.path.basename(EP.rstrip("/"))
E = f"{V}/episodes/{EP}"
C = os.path.abspath(os.environ.get("CONDENSED_DIR", f"{E}/work/condensed"))
R = os.path.abspath(os.environ.get("RENDER_DIR", f"{E}/render_condensed_v2"))
os.makedirs(R, exist_ok=True)

W, H, FPS = 1920, 1080, 30
ML = MR = 112
ICON_SC = 0.9          # единый масштаб пиктограмм по всему ролику
ICON_X = W - MR - 56   # центр правой колонки иконок (край ~ W-MR-15)
LEAD = 0.35  # с: анимация стартует чуть раньше голоса

STYLE = json.load(open(f"{V}/style.json", encoding="utf-8"))
FOOTER_URL = STYLE.get("cards", {}).get("footer_url", "")

EP_TAG = {"01-etl": "ETL", "02-formats": "форматы", "03-metadata": "метаданные",
          "04-docs": "документы", "05-architecture": "архитектура",
          "06-load": "загрузка", "07-streaming": "стриминг", "08-vm": "виртуалки",
          "09-mongodb": "MongoDB", "10-mongodb": "MongoDB", "11-sql-mongo": "SQL и MongoDB",
          "12-spark-rdd": "Spark RDD", "13-databricks": "Databricks"}.get(EP_ID, EP_ID)
EP_TITLE = {"01-etl": "ETL: от хаоса к порядку",
            "02-formats": "Форматы данных: от CSV до Parquet",
            "03-metadata": "Метаданные: паспорт данных",
            "04-docs": "Документы: текст в данные"}.get(EP_ID, f"LearnToCode · {EP_ID}")

# ---------------------------------------------------------------- палитра
LIGHT = dict(bg=(0xEA, 0xEB, 0xF0), fg=(0x13, 0x17, 0x1D), mut=(0x59, 0x63, 0x6F),
             acc=(0xC7, 0x3B, 0x19), blue=(0x1F, 0x6E, 0x9F), line=(0xC9, 0xCC, 0xD6))
DARK = dict(bg=(0x13, 0x17, 0x1D), fg=(0xF0, 0xF4, 0xFA), mut=(0x8B, 0x96, 0xA5),
            acc=(0xF0, 0x61, 0x40), blue=(0x64, 0xB5, 0xE6), line=(0x26, 0x2C, 0x35))

_F = {}
def font(kind, size):
    k = (kind, size)
    if k not in _F:
        if kind == "mono":
            _F[k] = ImageFont.truetype(f"{V}/fonts/DejaVuSansMono.ttf", size)
        else:
            _F[k] = ImageFont.truetype(f"{V}/fonts/Manrope-{ {'bold':'Bold','semi':'Semibold','reg':'Regular','med':'Medium','med-italic':'Medium-Italic'}[kind] }.ttf", size)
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

def txt_tracked(d, th, xy, s, fnt, col, alpha=1.0, tracking=2.0, uppercase=True):
    """Текст с разрядкой (как мелкие uppercase-лейблы в референсе)."""
    if alpha <= 0.01:
        return
    if uppercase:
        s = s.upper()
    x, y = xy
    c = mix(th["bg"], col, alpha)
    for ch in s:
        d.text((x, y), ch, font=fnt, fill=c)
        x += d.textlength(ch, font=fnt) + tracking


def header(d, th, label, meta, t, D):
    d.rectangle((ML, 76, ML + 28, 92), fill=th["acc"])
    txt(d, th, (ML + 44, 70), label, font("bold", 30), th["fg"])
    # мелкий трекнутый контекст выпуска (как брендовая строка референса)
    bw = d.textlength(label, font=font("bold", 30))
    try:
        num = int(EP_ID.split("-")[0])
    except Exception:
        num = 1
    kick = f"{EP_TAG} · выпуск {num:02d}"
    txt_tracked(d, th, (ML + 44 + bw + 30, 79), kick, font("semi", 23), th["mut"], 1.0, tracking=2.6)
    txt(d, th, (W - MR, 74), meta, font("reg", 28), th["mut"], anchor="ra")
    d.rectangle((ML, 117, W - MR, 120), fill=th["line"])
    fw = int((W - ML - MR) * clamp01(t / D))
    if fw > 0:
        d.rectangle((ML, 116, ML + fw, 121), fill=th["acc"])

def title(d, th, s, t):
    """заголовок «машинописью» за 0.9 с + акцентная линия, растущая под ним"""
    shown = s if t >= 1.0 else s[:int(len(s) * clamp01((t - 0.1) / 0.9))]
    d.text((ML, 168), shown, font=font("bold", 96), fill=th["fg"])
    p = reveal(t, 0.55, 0.65)
    if p > 0.01:
        bl = int(150 * ease(p))
        d.rectangle((ML, 292, ML + bl, 299), fill=th["acc"])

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
    colw = (W - 2 * ML - 80) // 2 if two_col else W - 2 * ML
    # авто-фит: самый длинный пункт обязан влезть в колонку (иначе наложение
    # текста на соседнюю колонку — так было в ep03 lead)
    fs = min(34, max(24, int(step * 0.62)))
    avail_w = colw - 40
    while fs > 18 and any(d.textlength(it_, font=font("reg", fs)) > avail_w for it_ in items):
        fs -= 1
    f_it = font("reg", fs)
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
            txt(d, th, (ML, 900), l1, f_c, th["mut"], a2)
            txt(d, th, (ML, 944), l2, f_c, th["mut"], a2)
        else:
            txt(d, th, (ML, 900), closing, f_c, th["mut"], a2)

def sc_rows(img, d, sc, win, D, t, th):
    """bullets: строки title+sub с разделителями + бегущий маркер активного пункта"""
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    items = sc.get("data", {}).get("items", [])
    n = len(items)
    has_code = bool(sc.get("data", {}).get("code"))
    y0, y1 = 320, (650 if has_code else 800)
    step = (y1 - y0) / max(n, 1)
    icons = sc.get("data", {}).get("icons", [])
    times = _row_times(n, win, D)
    for i, it in enumerate(items):
        t0 = times[i]
        a = reveal(t, t0, 0.5)
        y = y0 + i * step
        dy = int(12 * (1 - a))
        if a > 0.01:
            d.rectangle((ML - 30, y + dy + 12, ML - 18, y + dy + 24), fill=mix(th["bg"], th["acc"], a))
            txt(d, th, (ML, y + dy), it["title"], font("bold", 40), th["fg"], a)
            if it.get("sub"):
                txt(d, th, (ML, y + 56 + dy), it["sub"], font("reg", 30), th["mut"], a)
        if i < len(icons):
            # центр полосы между разделителями: сверху (y - 18) и снизу (y + step - 18)
            _icon(icons[i], d, th, ICON_X, y + step / 2 - 18, t, t0, a, sc=ICON_SC)
        rule(d, th, ML, W - MR, y + step - 18, p=clamp01((t - t0) / 0.4), h=2)
    if has_code:
        _draw_code_block(d, th, sc["data"]["code"], 686, t,
                         (win[0][0] if win else 0.0) + 0.9, 1.0)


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
        txt_tracked(d, th, (ML + j * cw, y + 4), h, font("semi", 27), th["mut"], a, tracking=2.4)
    rule(d, th, ML, W - MR, y + 52, p=a, h=3)
    y += 76
    # строки появляются строго сверху вниз и синхронно с речью (data.cues —
    # слова-подсказки); без подсказок — по абзацам, но монотонно
    cues = data.get("cues")
    frags = _sentence_times(sc.get("paras", []), _CUR[1], D) if cues else None
    rtimes, last = [], 0.0
    for ri in range(len(rows)):
        tc = _cue_pos(frags, cues[ri], last) if cues and ri < len(cues) else None
        if tc is None:
            tc = win[ri + 1][0] + 0.3 if ri + 1 < len(win) else (rtimes[-1] + 0.8 if rtimes else D * 0.3)
        tc = max(tc, last + (0.35 if ri else 0.0))
        rtimes.append(tc)
        last = tc
    for ri, row in enumerate(rows):
        t0 = rtimes[ri]
        a = reveal(t, t0, 0.5)
        dy = int(12 * (1 - a))
        for j, cell in enumerate(row):
            col = th["fg"] if j == 0 else (th["blue"] if j == 1 else th["acc"])
            fnt = font("bold", 32) if j == 0 else font("reg", 32)
            txt(d, th, (ML + j * cw, y + dy), str(cell), fnt, col, a)
        rule(d, th, ML, W - MR, y + 62, p=clamp01((t - t0) / 0.4), h=2)
        y += 92
    if sc.get("data", {}).get("code"):
        _draw_code_block(d, th, sc["data"]["code"], min(y + 8, 700), t,
                         (rtimes[-1] if rtimes else win[0][0]) + 0.7, 1.0)


def sc_cards(img, d, sc, win, D, t, th):
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    cols = sc.get("data", {}).get("cols", [])
    ncol = max(len(cols), 1)
    colw = (W - 2 * ML - 80 * (ncol - 1)) // ncol
    frags = _sentence_times(sc.get("paras", []), _CUR[1], D)
    has_code = bool(sc.get("data", {}).get("code"))
    any_big = any(c.get("lines") and len(c["lines"][0]) <= 12 for c in cols)
    code_top = (700 if any_big else 600) if has_code else None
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
            f_big = font("bold", 96)
            txt(d, th, (x0, 400 + dy), lines[0], f_big, th["acc"], a)
            # акцентная линия растёт под крупным значением (моушн как в референсе)
            bp = reveal(t, t0 + 0.25, 0.5)
            if bp > 0.01:
                bw_ = d.textlength(lines[0], font=f_big)
                d.rectangle((x0, 528, x0 + int(bw_ * ease(bp)), 534),
                            fill=mix(th["bg"], th["acc"], min(1.0, 0.85 * bp)))
            y = 568
            rest = lines[1:]
        else:
            y = 410
            rest = lines
        for ln in rest:
            txt(d, th, (x0, y + dy), ln, font("reg", 30), th["mut"], a)
            y += 48
        # пиктограмма колонки (единый словарь) справа от её заголовка
        if col.get("icon"):
            _icon(col["icon"], d, th, x0 + colw - 58, 354, t, t0, a, sc=ICON_SC)
        if col.get("code"):
            _col_code_block(d, th, x0, max(y + 34, 540), colw, col["code"], t, t0, a)
        # иллюстрация/схема в нижней части колонки
        illu = col.get("illu")
        diagram = col.get("diagram")
        if illu:
            _draw_illu(illu, d, th, x0, y + 22, colw, 250, t, t0, a)
        elif diagram:
            _draw_diagram(diagram, d, th, x0, y + 30, colw, 240, t, t0, a)
        if ci < ncol - 1:
            vx = x0 + colw + 40
            sep_end = int(min(330 + 500 * a, code_top - 16)) if has_code else 330 + int(500 * a)
            d.rectangle((vx, 330, vx + 3, sep_end), fill=th["line"])
    if has_code:
        _draw_code_block(d, th, sc["data"]["code"], code_top, t,
                         (win[0][0] if win else 0.0) + 0.9, 1.0)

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


def _row_times(n, win, D, cues=None, frags=None):
    """Монотонные времена появления n строк: по словам-подсказкам (если есть),
    иначе по абзацам; «лишние» строки сверх абзацев распределяются в последнем
    окне — строка никогда не появляется раньше предыдущей."""
    out, last = [], 0.0
    for i in range(n):
        tc = None
        if cues and frags and i < len(cues) and cues[i]:
            tc = _cue_pos(frags, cues[i], last)
        if tc is None:
            if i < len(win):
                tc = win[i][0] + 0.3
            elif win:
                rest = n - len(win)
                base = win[-1][0] + 0.3
                tc = base + max(0.5, D - base) * (i - len(win) + 1) / (rest + 1)
            else:
                tc = D * 0.3
        tc = max(tc, last + (0.35 if i else 0.0))
        out.append(tc); last = tc
    return out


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
    if kind not in ("extract", "transform", "load"):
        return _icon(kind, d, th, cx, cy, t, t0, a, sc=ICON_SC)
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


def _icon(name, d, th, cx, cy, t, t0, a, sc=1.0):
    """Анимированные контекстные пиктограммы сцен (единый набор)."""
    if a <= 0.02:
        return
    bg = th["bg"]
    def C(col, al=1.0):
        return mix(bg, col, a * al)
    blue = lambda al=1.0: C(th["blue"], al)
    acc = lambda al=1.0: C(th["acc"], al)
    mut = lambda al=1.0: C(th["mut"], al)
    u = 46 * sc
    wdt = max(3, int(round(4.5 * sc)))
    if name in ("db", "source"):
        bx, by, bw, bh = cx - 0.72 * u, cy - 0.55 * u, 1.44 * u, 1.15 * u
        d.ellipse((bx, by - 0.3 * u, bx + bw, by + 0.22 * u), outline=blue(), width=wdt)
        d.line([(bx, by - 0.04 * u), (bx, by + bh - 0.08 * u)], fill=blue(), width=wdt)
        d.line([(bx + bw, by - 0.04 * u), (bx + bw, by + bh - 0.08 * u)], fill=blue(), width=wdt)
        d.arc((bx, by + bh - 0.34 * u, bx + bw, by + bh + 0.2 * u), 0, 180, fill=blue(), width=wdt)
        for k in range(2):
            yy = by + bh * (0.35 + 0.3 * k) + 2 * math.sin(t * 1.6 + k * 2)
            d.line([(bx + 0.32 * u, yy), (bx + bw - 0.32 * u, yy)], fill=mut(0.8), width=max(2, wdt - 2))
    elif name == "api":
        d.rounded_rectangle((cx - u, cy - 0.72 * u, cx + u, cy + 0.72 * u), radius=int(0.28 * u), outline=blue(), width=wdt)
        d.text((cx, cy - 0.02 * u), "API", font=font("bold", int(34 * sc)), fill=blue(), anchor="mm")
        for k in range(3):
            aa = 0.35 + 0.5 * ((t * 0.9 + k / 3.0) % 1.0)
            d.ellipse((cx - 0.6 * u + k * 0.28 * u, cy - 0.5 * u, cx - 0.45 * u + k * 0.28 * u, cy - 0.35 * u), fill=acc(aa))
    elif name == "scrape":
        x0, y0, x1, y1 = cx - u, cy - 0.8 * u, cx + u, cy + 0.8 * u
        d.rounded_rectangle((x0, y0, x1, y1), radius=int(0.18 * u), outline=blue(), width=wdt)
        d.line([(x0, y0 + 0.4 * u), (x1, y0 + 0.4 * u)], fill=blue(0.8), width=max(2, wdt - 2))
        for k in range(3):
            d.ellipse((x0 + 0.2 * u + k * 0.3 * u, y0 + 0.13 * u, x0 + 0.32 * u + k * 0.3 * u, y0 + 0.25 * u), fill=acc())
        for r_ in range(2):
            for c_ in range(3):
                d.rectangle((x0 + 0.25 * u + c_ * 0.5 * u, y0 + 0.6 * u + r_ * 0.32 * u,
                            x0 + 0.55 * u + c_ * 0.5 * u, y0 + 0.82 * u + r_ * 0.32 * u), fill=mut(0.5))
        p = (t * 0.5) % 1.0
        px = x0 + 0.3 * u + p * 0.9 * u
        py = y0 + 0.62 * u + 0.3 * u * abs(math.sin(p * 3.0))
        d.polygon([(px, py), (px + 0.26 * u, py + 0.08 * u), (px + 0.1 * u, py + 0.16 * u), (px + 0.16 * u, py + 0.34 * u)], fill=acc())
    elif name == "logs":
        for k in range(4):
            yy = cy - 0.7 * u + k * 0.42 * u
            ln = (0.8 + 0.3 * ((k * 37) % 3) / 2) * u
            aa = 0.55 + 0.45 * ((t * 0.6 + k * 0.25) % 1.0 > 0.2)
            d.ellipse((cx - u, yy - 0.06 * u, cx - 0.86 * u, yy + 0.1 * u), fill=acc(0.9 * aa))
            d.line([(cx - 0.66 * u, yy + 0.02 * u), (cx - 0.66 * u + ln, yy + 0.02 * u)], fill=blue(0.85), width=max(3, wdt - 1))
    elif name == "events" or name == "wave":
        for off in range(2):
            pts = []
            for i in range(21):
                xx = cx - u + i * (2 * u) / 20
                yy = cy + (off - 0.5) * 0.45 * u + 0.22 * u * math.sin(i * 0.7 + t * 2.2 + off * 2.0)
                pts.append((xx, yy))
            d.line(pts, fill=blue() if off == 0 else acc(0.85), width=wdt, joint="curve")
    elif name in ("file", "doc", "report", "clipboard", "text"):
        x0, y0, x1, y1 = cx - 0.75 * u, cy - u, cx + 0.75 * u, cy + u
        d.rounded_rectangle((x0, y0, x1, y1), radius=int(0.15 * u), outline=blue(), width=wdt)
        d.line([(x1 - 0.45 * u, y0), (x1 - 0.45 * u, y0 + 0.42 * u), (x1, y0 + 0.42 * u)], fill=blue(0.9), width=max(2, wdt - 2))
        if name == "report":
            for k, hh in enumerate((0.25, 0.45, 0.7)):
                bx = x0 + 0.24 * u + k * 0.36 * u
                d.rectangle((bx, y1 - 0.18 * u - hh * u, bx + 0.22 * u, y1 - 0.18 * u), fill=acc(0.9))
        else:
            for k in range(3):
                yy = y0 + 0.55 * u + k * 0.28 * u
                ln = (0.85 - 0.2 * (k % 2)) * u
                d.line([(x0 + 0.22 * u, yy), (x0 + 0.22 * u + ln, yy)], fill=mut(0.85), width=max(3, wdt - 1))
            p = (t * 0.7) % 1.0
            d.ellipse((x0 + 0.3 * u + (1 - p) * 0.45 * u, y1 - 0.34 * u, x0 + 0.44 * u + (1 - p) * 0.45 * u, y1 - 0.2 * u), fill=acc())
    elif name == "json":
        d.text((cx - 0.55 * u, cy), "{", font=font("bold", int(52 * sc)), fill=blue(), anchor="mm")
        d.text((cx + 0.55 * u, cy), "}", font=font("bold", int(52 * sc)), fill=blue(), anchor="mm")
        for k in range(3):
            aa = 0.4 + 0.6 * ((t * 0.7 + k / 3.0) % 1.0)
            d.ellipse((cx - 0.24 * u + (k - 1) * 0.18 * u, cy - 0.44 * u, cx - 0.1 * u + (k - 1) * 0.18 * u, cy - 0.3 * u), fill=acc(aa))
        for k in range(2):
            d.line([(cx - 0.3 * u, cy + 0.12 * u + k * 0.24 * u), (cx + 0.32 * u, cy + 0.12 * u + k * 0.24 * u)], fill=blue(0.8), width=max(3, wdt - 1))
    elif name == "validate":
        pts = [(cx, cy - u), (cx + 0.8 * u, cy - 0.62 * u), (cx + 0.72 * u, cy + 0.28 * u),
               (cx, cy + u), (cx - 0.72 * u, cy + 0.28 * u), (cx - 0.8 * u, cy - 0.62 * u)]
        d.polygon(pts, outline=blue(), width=wdt)
        p = ease(((t - t0) * 0.4) % 1.0)
        tick = [(cx - 0.34 * u, cy + 0.02 * u), (cx - 0.06 * u, cy + 0.3 * u), (cx + 0.4 * u, cy - 0.26 * u)]
        npts = max(2, int(round(len(tick) * min(1.0, p + 0.35))))
        if p > 0.55:
            d.line(tick, fill=acc(), width=wdt, joint="curve")
    elif name == "clean":
        d.polygon([(cx - u, cy - 0.85 * u), (cx + u, cy - 0.85 * u), (cx + 0.24 * u, cy + 0.02 * u),
                   (cx + 0.24 * u, cy + 0.85 * u), (cx - 0.24 * u, cy + 0.85 * u), (cx - 0.24 * u, cy + 0.02 * u)],
                  outline=blue(), width=wdt)
        for k in range(4):
            p = ((t * 0.7 + k / 4.0) % 1.0)
            px = cx - 0.6 * u + k * 0.36 * u
            py = cy - 1.25 * u + p * 0.38 * u
            d.ellipse((px - 0.07 * u, py - 0.07 * u, px + 0.07 * u, py + 0.07 * u), fill=acc(0.9 * (1 - p * 0.4)))
    elif name == "normalize":
        d.text((cx - 0.15 * u, cy - 0.12 * u), "Aa", font=font("bold", int(46 * sc)), fill=acc(), anchor="mm")
        for k in range(2):
            yy = cy + 0.42 * u + k * 0.26 * u
            x1 = cx + (0.75 - 0.25 * k) * u
            d.line([(cx - 0.75 * u, yy), (x1, yy)], fill=blue(0.85), width=max(3, wdt - 1))
    elif name == "tokenize":
        p = 0.5 + 0.5 * math.sin(t * 1.4)
        for k, dx_ in enumerate((-0.75, 0.0, 0.75)):
            px = cx + dx_ * u * p
            col = acc() if k == 1 else blue()
            d.rounded_rectangle((px - 0.16 * u, cy - 0.16 * u, px + 0.16 * u, cy + 0.16 * u), radius=int(0.06 * u), fill=col)
        d.line([(cx, cy - 0.5 * u), (cx, cy - 0.22 * u)], fill=mut(0.7), width=max(2, wdt - 2))
    elif name in ("enrich", "owner"):
        if name == "enrich":
            d.rounded_rectangle((cx - 0.8 * u, cy - 0.55 * u, cx + 0.4 * u, cy + 0.8 * u), radius=int(0.14 * u), outline=blue(), width=wdt)
            for k in range(2):
                d.line([(cx - 0.55 * u, cy - 0.1 * u + k * 0.3 * u), (cx + 0.15 * u, cy - 0.1 * u + k * 0.3 * u)], fill=mut(0.8), width=max(3, wdt - 1))
            p = 0.5 + 0.5 * math.sin(t * 2.4)
            d.line([(cx + 0.62 * u, cy - 0.6 * u), (cx + 0.62 * u, cy - 0.1 * u)], fill=acc(0.5 + 0.5 * p), width=wdt)
            d.line([(cx + 0.38 * u, cy - 0.35 * u), (cx + 0.86 * u, cy - 0.35 * u)], fill=acc(0.5 + 0.5 * p), width=wdt)
        else:
            d.ellipse((cx - 0.42 * u, cy - u, cx + 0.42 * u, cy - 0.16 * u), outline=blue(), width=wdt)
            d.arc((cx - 0.95 * u, cy + 0.05 * u, cx + 0.95 * u, cy + 1.5 * u), 200, 340, fill=blue(), width=wdt)
            d.ellipse((cx + 0.4 * u, cy - 0.9 * u, cx + 0.95 * u, cy - 0.35 * u), fill=acc())
            d.line([(cx + 0.52 * u, cy - 0.63 * u), (cx + 0.64 * u, cy - 0.52 * u), (cx + 0.84 * u, cy - 0.74 * u)], fill=bg, width=max(2, wdt - 1))
    elif name == "gears":
        ang = t * 1.1
        d.polygon(_gear_poly(cx - 0.3 * u, cy, 0.85 * u, 8, ang), fill=blue())
        d.ellipse((cx - 0.3 * u - 0.28 * u, cy - 0.28 * u, cx - 0.3 * u + 0.28 * u, cy + 0.28 * u), fill=bg)
        d.polygon(_gear_poly(cx + 0.65 * u, cy + 0.5 * u, 0.5 * u, 6, -ang * 1.3), fill=acc())
        d.ellipse((cx + 0.65 * u - 0.15 * u, cy + 0.5 * u - 0.15 * u, cx + 0.65 * u + 0.15 * u, cy + 0.5 * u + 0.15 * u), fill=bg)
    elif name == "rows":
        for k in range(3):
            yy = cy - 0.62 * u + k * 0.5 * u
            d.rounded_rectangle((cx - 0.85 * u, yy, cx + 0.85 * u, yy + 0.3 * u), radius=int(0.1 * u), outline=blue(), width=wdt)
    elif name == "columns":
        for k in range(3):
            xx = cx - 0.72 * u + k * 0.5 * u
            d.rounded_rectangle((xx, cy - 0.8 * u, xx + 0.3 * u, cy + 0.8 * u), radius=int(0.1 * u),
                                fill=acc() if k == 1 else None, outline=blue(), width=wdt)
    elif name == "compress":
        p = 0.5 + 0.5 * math.sin(t * 1.8)
        for k in range(3):
            yy = cy - 0.55 * u + k * 0.55 * u
            half = (0.85 - 0.12 * k) * u * (0.75 + 0.25 * p)
            d.rounded_rectangle((cx - half, yy - 0.1 * u, cx + half, yy + 0.18 * u), radius=int(0.08 * u), fill=blue(0.9))
        for sx in (-1, 1):
            d.line([(cx + sx * 0.95 * u, cy - 0.7 * u), (cx + sx * 0.95 * u, cy + 0.7 * u)], fill=acc(), width=wdt)
            d.line([(cx + sx * 0.95 * u, cy), (cx + sx * 0.72 * u, cy)], fill=acc(), width=wdt)
    elif name in ("quote", "escape", "binary", "code"):
        glyph = {"quote": "«»", "escape": "\\n", "binary": "01", "code": "</>"}[name]
        gsz = 86 if name == "quote" else 62
        d.text((cx, cy - 0.02 * u), glyph, font=font("bold", int(gsz * sc)),
               fill=blue() if name != "quote" else acc(), anchor="mm")
        if name == "binary":
            for k in range(4):
                aa = 0.35 + 0.55 * ((t * 0.8 + k / 4.0) % 1.0)
                d.ellipse((cx - 0.6 * u + k * 0.4 * u - 0.07 * u, cy + 0.62 * u - 0.07 * u,
                           cx - 0.6 * u + k * 0.4 * u + 0.07 * u, cy + 0.62 * u + 0.07 * u), fill=acc(aa))
    elif name == "sum":
        d.text((cx - 0.2 * u, cy - 0.1 * u), "Σ", font=font("bold", int(62 * sc)), fill=blue(), anchor="mm")
        for k, hh in enumerate((0.3, 0.55, 0.8)):
            bx = cx + 0.45 * u + k * 0.24 * u
            d.rectangle((bx, cy + 0.6 * u - hh * u, bx + 0.16 * u, cy + 0.6 * u), fill=acc(0.9))
    elif name == "join":
        d.ellipse((cx - 1.0 * u, cy - 0.7 * u, cx + 0.15 * u, cy + 0.7 * u), outline=blue(), width=wdt)
        d.ellipse((cx - 0.15 * u, cy - 0.7 * u, cx + 1.0 * u, cy + 0.7 * u), outline=acc(), width=wdt)
        p = 0.5 + 0.5 * math.sin(t * 2.0)
        d.ellipse((cx - 0.12 * u, cy - 0.18 * u, cx + 0.12 * u, cy + 0.18 * u), fill=acc(0.4 + 0.4 * p))
    elif name in ("presentation", "chart"):
        d.rounded_rectangle((cx - u, cy - 0.78 * u, cx + u, cy + 0.78 * u), radius=int(0.18 * u), outline=blue(), width=wdt)
        for k, hh in enumerate((0.28, 0.5, 0.78)):
            bx = cx - 0.62 * u + k * 0.46 * u
            hh2 = hh * (0.85 + 0.15 * math.sin(t * 1.6 + k))
            d.rectangle((bx, cy + 0.55 * u - hh2 * u, bx + 0.26 * u, cy + 0.55 * u), fill=acc(0.9))
    elif name == "check":
        d.rounded_rectangle((cx - 0.85 * u, cy - 0.85 * u, cx + 0.85 * u, cy + 0.85 * u), radius=int(0.2 * u), outline=blue(), width=wdt)
        d.line([(cx - 0.42 * u, cy + 0.02 * u), (cx - 0.1 * u, cy + 0.34 * u), (cx + 0.46 * u, cy - 0.34 * u)], fill=acc(), width=wdt, joint="curve")
    elif name in ("idempotent", "retry"):
        rr = 0.8 * u
        ang = (t * 1.2) % (2 * math.pi)
        d.arc((cx - rr, cy - rr, cx + rr, cy + rr), 30, 330, fill=blue(), width=wdt)
        hx = cx + rr * math.cos(math.radians(-30)); hy = cy + rr * math.sin(math.radians(-30))
        d.polygon([(hx + 0.28 * u, hy - 0.05 * u), (hx - 0.18 * u, hy - 0.34 * u), (hx - 0.1 * u, hy + 0.3 * u)], fill=blue())
        px = cx + rr * 0.72 * math.cos(ang); py = cy + rr * 0.72 * math.sin(ang)
        d.ellipse((px - 0.12 * u, py - 0.12 * u, px + 0.12 * u, py + 0.12 * u), fill=acc())
        if name == "idempotent":
            d.line([(cx - 0.3 * u, cy), (cx + 0.3 * u, cy)], fill=mut(0.8), width=wdt)
        else:
            for k in range(2):
                d.ellipse((cx - 0.25 * u + k * 0.34 * u - 0.06 * u, cy - 0.06 * u, cx - 0.25 * u + k * 0.34 * u + 0.06 * u, cy + 0.06 * u), fill=mut(0.8))
    elif name == "schedule":
        x0, y0, x1, y1 = cx - 0.85 * u, cy - 0.75 * u, cx + 0.85 * u, cy + 0.85 * u
        d.rounded_rectangle((x0, y0, x1, y1), radius=int(0.14 * u), outline=blue(), width=wdt)
        d.line([(x0, y0 + 0.35 * u), (x1, y0 + 0.35 * u)], fill=blue(0.85), width=max(2, wdt - 2))
        for k in range(2):
            tx = x0 + (0.29 + 0.42 * k) * (x1 - x0)
            d.line([(tx, y0 - 0.12 * u), (tx, y0 + 0.16 * u)], fill=blue(), width=wdt)
        act = int((t * 0.8) % 5)
        for r_ in range(2):
            for c_ in range(3):
                px = x0 + 0.24 * u + c_ * 0.48 * u; py = y0 + 0.62 * u + r_ * 0.42 * u
                fillc = acc() if (r_ * 3 + c_) == act else mut(0.6)
                d.ellipse((px - 0.09 * u, py - 0.09 * u, px + 0.09 * u, py + 0.09 * u), fill=fillc)
    elif name == "dag":
        pts = [(cx - 0.9 * u, cy), (cx - 0.15 * u, cy - 0.62 * u), (cx - 0.15 * u, cy + 0.62 * u), (cx + 0.85 * u, cy)]
        for a0, b0 in ((0, 1), (0, 2), (1, 3), (2, 3)):
            d.line([pts[a0], pts[b0]], fill=blue(0.8), width=max(3, wdt - 1))
        for i, (px, py) in enumerate(pts):
            col = acc() if i in (1, 2) else blue()
            d.ellipse((px - 0.18 * u, py - 0.18 * u, px + 0.18 * u, py + 0.18 * u), fill=col)
        p = (t * 0.5) % 1.0
        px = pts[0][0] + (pts[3][0] - pts[0][0]) * p
        py = pts[0][1] + (pts[3][1] - pts[0][1]) * p + 0.5 * u * math.sin(p * 6.0)
        d.ellipse((px - 0.1 * u, py - 0.1 * u, px + 0.1 * u, py + 0.1 * u), fill=acc())
    elif name == "monitor":
        d.rounded_rectangle((cx - u, cy - 0.75 * u, cx + u, cy + 0.75 * u), radius=int(0.16 * u), outline=blue(), width=wdt)
        pts = []
        for i in range(25):
            sh = (i / 24.0 - (t * 0.35) % 1.0)
            yy = cy + 0.38 * u * math.exp(-(sh * 7) ** 2) - 0.38 * u * math.exp(-((sh - 0.18) * 9) ** 2)
            pts.append((cx - 0.82 * u + i * 1.64 * u / 24, yy))
        d.line(pts, fill=acc(), width=wdt, joint="curve")
    elif name == "person":
        d.ellipse((cx - 0.38 * u, cy - 0.95 * u, cx + 0.38 * u, cy - 0.19 * u), outline=blue(), width=wdt)
        d.arc((cx - 0.86 * u, cy + 0.1 * u, cx + 0.86 * u, cy + 1.35 * u), 190, 350, fill=blue(), width=wdt)
    elif name == "image":
        d.rounded_rectangle((cx - u, cy - 0.72 * u, cx + u, cy + 0.72 * u), radius=int(0.14 * u), outline=blue(), width=wdt)
        d.polygon([(cx - 0.72 * u, cy + 0.5 * u), (cx - 0.2 * u, cy - 0.25 * u), (cx + 0.2 * u, cy + 0.5 * u)], fill=mut(0.7))
        d.polygon([(cx - 0.05 * u, cy + 0.5 * u), (cx + 0.35 * u, cy - 0.1 * u), (cx + 0.75 * u, cy + 0.5 * u)], fill=blue(0.85))
        d.ellipse((cx + 0.35 * u, cy - 0.48 * u, cx + 0.62 * u, cy - 0.21 * u), fill=acc())
    elif name in ("warehouse", "store"):
        x0, y0, x1, y1 = cx - u, cy - 0.8 * u, cx + u, cy + 0.8 * u
        d.rounded_rectangle((x0, y0, x1, y1), radius=int(0.12 * u), outline=blue(), width=wdt)
        d.line([(x0 + 6, y0 + 0.5 * u), (x1 - 6, y0 + 0.5 * u)], fill=blue(0.9), width=max(2, wdt - 2))
        d.line([(cx, y0 + 6), (cx, y1 - 6)], fill=blue(0.9), width=max(2, wdt - 2))
        p = (t * 0.7) % 1.0
        ay = y0 - 0.95 * u + p * 0.55 * u
        d.line([(cx, ay - 0.2 * u), (cx, ay)], fill=acc(), width=wdt)
        d.polygon([(cx, ay + 0.14 * u), (cx - 0.16 * u, ay - 0.06 * u), (cx + 0.16 * u, ay - 0.06 * u)], fill=acc())
        for k in range(2):
            ul = clamp01(((t - t0) * 0.6 - k * 0.5) % 2.0)
            if ul > 0.05:
                yy = y0 + (0.5 if k == 0 else 0.0) + 0.08 * u
                d.rectangle((x0 + 0.14 * u + (k % 2) * 0.5 * u, yy, x0 + 0.34 * u + (k % 2) * 0.5 * u,
                            yy + 0.26 * u), fill=acc(0.5 * ul))
    elif name == "table":
        x0, y0, x1, y1 = cx - u, cy - 0.8 * u, cx + u, cy + 0.8 * u
        d.rounded_rectangle((x0, y0, x1, y1), radius=int(0.12 * u), outline=blue(), width=wdt)
        d.line([(x0, y0 + 0.3 * u), (x1, y0 + 0.3 * u)], fill=blue(), width=wdt)
        for c_ in range(1, 3):
            xx = x0 + c_ * (x1 - x0) / 3
            d.line([(xx, y0 + 0.3 * u), (xx, y1)], fill=blue(0.8), width=max(2, wdt - 2))
        for r_ in range(1, 3):
            yy = y0 + 0.3 * u + r_ * (y1 - y0 - 0.3 * u) / 3
            d.line([(x0, yy), (x1, yy)], fill=blue(0.8), width=max(2, wdt - 2))
        d.rectangle((x0 + 2, y0 + 2, x1 - 2, y0 + 0.3 * u), fill=acc(0.35))
    elif name == "lake":
        for r_ in range(2):
            for c_ in range(3):
                bx = cx - 0.9 * u + c_ * 0.62 * u
                by_ = cy - 0.55 * u + r_ * 0.55 * u
                d.rounded_rectangle((bx, by_, bx + 0.5 * u, by_ + 0.38 * u), radius=int(0.08 * u),
                                    fill=acc() if (r_ + c_) % 3 == 0 else blue(0.9))
    elif name == "accumulate":
        for k in range(3):
            yy = cy + 0.5 * u - k * 0.38 * u
            d.rounded_rectangle((cx - 0.8 * u, yy, cx + 0.8 * u, yy + 0.26 * u), radius=int(0.1 * u),
                                outline=blue(0.95 - 0.15 * k), width=wdt)
        p = (t * 0.7) % 1.0
        ax = cx + 1.0 * u
        ay = cy - 0.9 * u + p * 1.4 * u
        d.line([(ax, ay), (ax, ay + 0.3 * u)], fill=acc(), width=wdt)
        d.polygon([(ax, ay + 0.5 * u), (ax - 0.2 * u, ay + 0.22 * u), (ax + 0.2 * u, ay + 0.22 * u)], fill=acc())
    elif name == "chaos":
        rr = random.Random(7)
        for k in range(11):
            px = cx + (rr.random() - 0.5) * 1.9 * u + 0.1 * u * math.sin(t * 2 + k)
            py = cy + (rr.random() - 0.5) * 1.3 * u + 0.1 * u * math.cos(t * 1.7 + k * 2)
            ang0 = rr.random() * 3.14
            ang = ang0 + 0.3 * math.sin(t * 1.3 + k)
            pts = []
            for dx, dy in ((-0.16, -0.1), (0.16, -0.1), (0.16, 0.1), (-0.16, 0.1)):
                pts.append((px + (dx * math.cos(ang) - dy * math.sin(ang)) * u,
                            py + (dx * math.sin(ang) + dy * math.cos(ang)) * u))
            col = (th["acc"], th["blue"], th["mut"])[k % 3]
            d.polygon(pts, fill=C(col, 0.85))


def _draw_journey(d, th, t, t0, a):
    """Иллюстрация-путь для сцены-оглавления: хаос → источник → таблица →
    озеро → трансформация → отчёт; точки данных бегут по дороге."""
    if a <= 0.02:
        return
    y = 800
    x_l, x_r = ML + 60, W - MR - 60
    # 4 значка: сырьё/источник -> загрузка в хранилище -> трансформация -> отчёт
    nodes = ["db", "warehouse", "gears", "report"]
    n = len(nodes)
    xs = [x_l + (x_r - x_l) * (i + 0.5) / n for i in range(n)]
    d.line([(x_l, y), (x_r, y)], fill=mix(th["bg"], th["line"], a), width=3)
    for k in range(6):
        p = ((t - t0) * 0.14 + k / 6.0) % 1.0
        px = x_l + p * (x_r - x_l)
        py = y + 14 * math.sin(p * 12.0 + k)
        aa = a * (math.sin(math.pi * p) ** 0.6)
        col = th["acc"] if k % 2 else th["blue"]
        d.ellipse((px - 5, py - 5, px + 5, py + 5), fill=mix(th["bg"], col, aa * 0.9))
    for i, nm in enumerate(nodes):
        ai = reveal(t, t0 + 1.2 + i * 0.9, 0.6) * a
        _icon(nm, d, th, xs[i], y, t, t0, ai, sc=ICON_SC)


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
    arrow_w = 58
    pad_x = 26
    # подбор кегля: шаги в боксах (flow-диаграмма как в референсе)
    for size in ((50, 42, 36, 30) if icons else (56, 46, 38, 32)):
        fnt = font("bold", size)
        tw = [d.textlength(s, font=fnt) for s in steps]
        bws = [t_ + 2 * pad_x for t_ in tw]
        total = sum(bws) + arrow_w * (n - 1)
        if total <= avail:
            break
    box_h = size + 46
    cy = 640 if icons else 580
    xs = []
    x = (W - total) / 2
    for w_ in bws:
        xs.append(x)
        x += w_ + arrow_w
    times = _chain_times(sc, win, D, _CUR[1])
    for i, s in enumerate(steps):
        t0 = times[i] if i < len(times) else D * 0.5
        a = reveal(t, t0, 0.45)
        if a <= 0.01:
            continue
        dy = int(14 * (1 - a))
        x0 = xs[i]; x1 = xs[i] + bws[i]
        y0b = cy - box_h / 2 + dy; y1b = cy + box_h / 2 + dy
        # лёгкая акцентная вспышка рамки в момент появления -> спокойная линия
        flash = clamp01((t - t0) / 0.9)
        bcol = mix(mix(th["bg"], th["acc"], 1.0), mix(th["bg"], th["line"], 1.0), flash)
        d.rounded_rectangle((x0, y0b, x1, y1b), radius=16,
                            fill=mix(th["bg"], th["fg"], 0.045 * a),
                            outline=mix(th["bg"], bcol, a), width=3)
        txt(d, th, ((x0 + x1) / 2, cy - 2 + dy), s, fnt, th["fg"], a, anchor="mm")
        if icons and i < len(icons):
            _draw_chain_icon(icons[i], d, th, (x0 + x1) / 2, cy - box_h / 2 - 96, t, t0, a)
    # стрелка появляется только когда видны оба её звена
    for i in range(n - 1):
        ta = max(times[i] if i < len(times) else 0.0,
                 times[i + 1] if i + 1 < len(times) else 0.0)
        ap = reveal(t, ta, 0.45)
        if ap <= 0.01:
            continue
        ax0 = xs[i] + bws[i] + 12
        ax1 = xs[i] + bws[i] + arrow_w - 12
        tip = ax0 + (ax1 - ax0) * ease(ap)
        c = mix(th["bg"], th["acc"], ap)
        if tip - 18 > ax0:
            d.line([(ax0, cy), (tip - 12, cy)], width=5, fill=c)
        d.polygon([(tip, cy), (tip - 16, cy - 10), (tip - 16, cy + 10)], fill=c)

def sc_summary(img, d, sc, win, D, t, th):
    header(d, th, "LearnToCode", f"{SCENES.index(_CUR[0]) + 1:02d} / {len(SCENES):02d}", t, D)
    title(d, th, sc["header"], t)
    data = sc.get("data", {})
    points = data.get("points", [])
    icons = data.get("icons", [])
    n = len(points)
    y0, y1 = 330, 800
    step = (y1 - y0) / max(n, 1)
    cues = data.get("cues")
    frags = _sentence_times(sc.get("paras", []), _CUR[1], D) if cues else None
    times = _row_times(n, win, D, cues, frags)
    f_num = font("bold", 60)
    num_x = ML + 64
    for i, s in enumerate(points):
        t0 = times[i]
        a = reveal(t, t0, 0.5)
        y = y0 + i * step
        cy_row = y + step / 2 - 16
        dy = int(12 * (1 - a))
        # крупная акцентная цифра со счётчиком (как KPI-числа референса)
        cnt = int(round((i + 1) * ease(clamp01((t - t0) / 0.45))))
        txt(d, th, (num_x, cy_row + 2 + dy), f"{cnt:02d}", f_num, th["acc"], a, anchor="mm")
        # кегль подбирается под свободную ширину (не залезать на иконку справа)
        avail = (ICON_X - 58) - (ML + 150)
        f_i = font("reg", 35)
        for sz in (35, 32, 29, 26, 23):
            f_i = font("reg", sz)
            if d.textlength(s, font=f_i) <= avail:
                break
        txt(d, th, (ML + 150, cy_row - f_i.size * 0.62 + dy), s, f_i, th["fg"], a)
        if i < len(icons):
            _icon(icons[i], d, th, ICON_X, cy_row, t, t0, a, sc=ICON_SC)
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
    ic = data.get("icons", {})
    if ic:
        _icon(ic.get("left", "image"), d, th, x0 + 50, 346, t, win[0][0] + 0.8, reveal(t, win[0][0] + 0.8, 0.7), sc=ICON_SC)
        _icon(ic.get("mid", "json"), d, th, (x0 + x1) // 2, 346, t, win[1][0] + 0.6, reveal(t, win[1][0] + 0.6, 0.7), sc=ICON_SC)
        _icon(ic.get("right", "table"), d, th, x1 - 50, 346, t, win[0][0] + 1.6, reveal(t, win[0][0] + 1.6, 0.7), sc=ICON_SC)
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
    caption(d, th, data.get("caption", "крайности шкалы тоже данные: их извлекают и кладут в хранилище"), t, win[-1][0] if win else 2.0)

def _code_line(d, th, x, y, line, fnt, lang, a, is_header=False):
    """Строка моноширинного кода с подсветкой токенов."""
    bg = th["bg"]
    def col(c, al=1.0):
        return mix(bg, c, a * al)
    if lang in ("csv", "tsv", "fixed"):
        if lang == "fixed":
            d.text((x, y), line, font=fnt, fill=col(th["blue"] if is_header else th["fg"]))
            return
        sep = "," if lang == "csv" else "→"
        cx = x
        for ch in line:
            c = col(th["acc"]) if ch == sep else col(th["blue"] if is_header else th["fg"])
            d.text((cx, y), ch, font=fnt, fill=c)
            cx += d.textlength(ch, font=fnt)
        return
    if lang == "json":
        toks = re.findall(r'"(?:[^"\\]|\\.)*"\s*:|"(?:[^"\\]|\\.)*"|[\[\]{}:,]|-?\d+(?:\.\d+)?|\s+|[^\s\[\]{}:,]+', line)
    else:  # xml
        toks = re.findall(r'<[^>]*>|[^<]+', line)
    cx = x
    for tk in toks:
        if lang == "json":
            if tk.strip() == "":
                fill = col(th["fg"])
            elif re.match(r'^".*"\s*:$', tk):
                fill = col(th["blue"])
            elif tk.startswith('"'):
                fill = col(th["acc"])
            elif tk in "{}[],:":
                fill = col(th["mut"])
            else:
                fill = col(th["fg"])
        else:
            fill = col(th["blue"]) if tk.startswith("<") else col(th["fg"])
        d.text((cx, y), tk, font=fnt, fill=fill)
        cx += d.textlength(tk, font=fnt)


def _col_code_block(d, th, x0, y_top, colw, code, t, t0, a, y_bottom=1000):
    """Небольшой блок-пример (CSV/TSV/fixed) внутри колонки cards."""
    lines = code.get("lines", [])
    if not lines:
        return
    lang = code.get("lang", "csv")
    caption = code.get("caption", "")
    bg = th["bg"]
    pad = 20
    cap_h = 34 if caption else 0
    avail_w = colw - 2 * pad
    avail_h = y_bottom - y_top - 2 * pad - cap_h
    fs = 28
    while fs > 12:
        lh = int(fs * 1.34)
        f = font("mono", fs)
        cw = max(d.textlength(x, font=f) for x in lines)
        if cw <= avail_w and len(lines) * lh <= avail_h:
            break
        fs -= 1
    lh = int(fs * 1.34)
    f = font("mono", fs)
    ph = len(lines) * lh + 2 * pad + cap_h
    aa = reveal(t, t0 - 0.1, 0.5) * a
    if aa <= 0.01:
        return
    d.rounded_rectangle((x0, y_top, x0 + colw, y_top + ph), radius=14,
                        fill=mix(bg, th["fg"], 0.05 * aa), outline=mix(bg, th["line"], aa), width=2)
    for i, ln in enumerate(lines):
        la = reveal(t, t0 + 0.10 * i, 0.35) * a
        if la > 0.02:
            _code_line(d, th, x0 + pad, y_top + pad + i * lh, ln, f, lang, la,
                       is_header=(lang in ("csv", "tsv", "fixed") and i == 0))
    if caption:
        ca = reveal(t, t0 + 0.5 + 0.1 * len(lines), 0.5) * a
        txt(d, th, (x0 + pad, y_top + ph - 32), caption, font("reg", 22), th["mut"], ca)


def _draw_code_block(d, th, code, y_top, t, t0, a, y_bottom=1012):
    """Панель с образцом формата (CSV/JSON/XML): заголовок-линии + аннотации."""
    lines = code.get("lines", [])
    if not lines:
        return
    lang = code.get("lang", "csv")
    anns = code.get("annotations") or []
    caption = code.get("caption", "")
    bg = th["bg"]
    panel_w = W - 2 * ML
    pad = 26
    ann_w = 860 if anns else 0
    avail_code_w = panel_w - 2 * pad - (ann_w + 70 if anns else 0)
    avail_h = y_bottom - y_top - 2 * pad - (40 if caption else 0)
    fs = 30
    while fs > 15:
        lh = int(fs * 1.34)
        f = font("mono", fs)
        cw = max(d.textlength(x, font=f) for x in lines)
        if cw <= avail_code_w and len(lines) * lh <= avail_h:
            break
        fs -= 1
    lh = int(fs * 1.34)
    f = font("mono", fs)
    cw = max(d.textlength(x, font=f) for x in lines)
    ph = len(lines) * lh + 2 * pad
    if caption:
        ph += 40
    panel_h = ph
    aa = reveal(t, t0 - 0.1, 0.5) * a
    if aa <= 0.01:
        return
    d.rounded_rectangle((ML, y_top, ML + panel_w, y_top + panel_h), radius=16,
                        fill=mix(bg, th["fg"], 0.05 * aa), outline=mix(bg, th["line"], aa), width=2)
    for i, ln in enumerate(lines):
        la = reveal(t, t0 + 0.10 * i, 0.35) * a
        if la <= 0.02:
            continue
        _code_line(d, th, ML + pad, y_top + pad + i * lh, ln, f, lang, la,
                   is_header=(lang == "csv" and i == 0))
    if anns:
        ax = ML + pad + cw + 70
        f_a = font("reg", 25)
        while f_a.size > 17 and any(d.textlength(tx, font=f_a) > (ML + panel_w - pad - ax) for _, tx in anns):
            f_a = font("reg", f_a.size - 1)
        for j, (li, tx) in enumerate(anns):
            ta = reveal(t, t0 + 0.55 + 0.35 * j, 0.45) * a
            if ta <= 0.02 or li >= len(lines):
                continue
            yy = y_top + pad + li * lh + max(0, (lh - f_a.size) // 2)
            d.ellipse((ax - 16, yy + f_a.size // 2 - 4, ax - 8, yy + f_a.size // 2 + 4),
                      fill=mix(bg, th["acc"], ta))
            txt(d, th, (ax, yy), tx, f_a, th["mut"], ta)
    if caption:
        ca = reveal(t, t0 + 0.5 + 0.1 * len(lines), 0.5) * a
        txt(d, th, (ML + pad, y_top + panel_h - 38), caption, font("reg", 25), th["mut"], ca)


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
    num, _ordw, _t = _episode_meta()
    header(d, th, "LearnToCode", "вступление", t, dur)
    title(d, th, EP_TITLE, t)
    a = reveal(t, 1.2, 0.8)
    txt(d, th, (ML, 320), "короткий пересказ лекции: одно видео — одна мысль", font("reg", 36), th["mut"], a)
    caption(d, th, "видео обработано с помощью ИИ", t, 1.6)

_ORD = {1: "Первый", 2: "Второй", 3: "Третий", 4: "Четвёртый", 5: "Пятый",
        6: "Шестой", 7: "Седьмой", 8: "Восьмой", 9: "Девятый", 10: "Десятый",
        11: "Одиннадцатый", 12: "Двенадцатый", 13: "Тринадцатый",
        14: "Четырнадцатый", 15: "Пятнадцатый"}


def _episode_meta():
    """(номер, порядковое слово, оригинальное название выпуска как на YouTube).
    Название берётся из episodes/<ep>/work/publish_payload.json (title)."""
    import glob as _g
    num = 1
    try:
        num = int(os.path.basename(E.rstrip("/")).split("-")[0])
    except Exception:
        pass
    title = ""
    for p_ in (f"{C}/../publish_payload.json", f"{E}/work/publish_payload.json",
               f"{E}/publish_payload.json", f"{C}/../desc.txt"):
        if not os.path.exists(p_):
            continue
        try:
            if p_.endswith(".json"):
                title = (json.load(open(p_, encoding="utf-8")).get("title") or "").strip()
            else:
                lines = [x.strip() for x in open(p_, encoding="utf-8") if x.strip()]
                title = lines[0] if lines else ""
            if title:
                break
        except Exception:
            pass
    return num, _ORD.get(num, f"{num}-й"), (title or EP_TITLE)


def _wrap(d, text, fnt, maxw):
    lines, cur = [], ""
    for w_ in text.split():
        cand = (cur + " " + w_).strip()
        if cur and d.textlength(cand, font=fnt) > maxw:
            lines.append(cur); cur = w_
        else:
            cur = cand
    if cur:
        lines.append(cur)
    return lines


def _outro_title_lines(raw):
    """Оригинальное название YouTube -> (первая строка, [пункты]):
    первая строка «<Теоретическая|Практическая> часть NN.» (с точкой);
    далее по предложению на пункт « - <тема>» БЕЗ точки в конце
    (дефисные слова слитно: ETL- процесса -> ETL-процесса).
    None — если название не по шаблону (тогда обычный перенос)."""
    import re as _re
    t = " ".join(raw.split())
    t = _re.sub(r"(?<=[A-Za-zА-Яа-я0-9])-\s+(?=[a-zа-яё])", "-", t)
    m = _re.match(r"(?i)\s*(теоретическая|практическая)\s*часть\s*[-–—:]?\s*(\d+)\s*[.]?\s*(.*)$", t)
    if not m:
        return None
    part = "Теоретическая" if m.group(1).lower().startswith("теор") else "Практическая"
    first = f"{part} часть {m.group(2)}"      # без точки в конце
    items = []
    for sent in _re.split(r"(?<=\.)\s+", m.group(3)):
        sent = sent.strip().rstrip(".").strip()
        if sent:
            items.append(" - " + sent)
    return first, items


def draw_outro(img, d, t, dur, th):
    num, ordw, yt_title = _episode_meta()
    a1 = reveal(t, 0.2, 0.7)
    txt(d, th, (ML, 140), "Спасибо за просмотр.", font("bold", 70), th["fg"], a1)
    # название выпуска (как на YouTube) — акцентом, разбито по структуре:
    # «Теоретическая часть NN.» + « - <пункт>.» на каждое предложение
    maxw = W - ML - MR
    indent = 96   # подтемы сдвинуты вправо — чувствуется вложенность
    tl = _outro_title_lines(yt_title)
    a3 = reveal(t, 0.9, 0.7)
    yy = 300
    if tl:
        first, items = tl
        # первая строка («Теоретическая часть NN.») — текущим крупным кеглем
        size1 = 76
        for size1 in (80, 74, 68, 62, 56, 50):
            f_t = font("bold", size1)
            if d.textlength(first, font=f_t) <= maxw:
                break
        # пункты тем — тем же шрифтом, но заметно меньше, без точек в конце
        size2 = int(round(size1 * 0.70 / 2)) * 2
        for size2 in range(size2, 30, -2):
            f_i = font("bold", size2)
            if all(d.textlength(x, font=f_i) <= maxw - indent for x in items):
                break
        f_i = font("bold", size2)
        f_t = font("bold", size1)
        txt(d, th, (ML, yy), first, f_t, th["acc"], a3)
        yy += int(size1 * 1.24)
        for it_ in items:
            txt(d, th, (ML + indent, yy), it_, f_i, th["acc"], a3)
            yy += int(size2 * 1.30)
    else:
        size, lines = 80, []
        for size in (80, 74, 68, 62, 56, 50, 44):
            f_t = font("bold", size)
            lines = _wrap(d, yt_title, f_t, maxw)
            if len(lines) <= 3:
                break
        f_t = font("bold", size)
        for ln in lines:
            txt(d, th, (ML, yy), ln, f_t, th["acc"], a3)
            yy += int(size * 1.14)
    a4 = reveal(t, 2.1, 0.7)
    txt(d, th, (ML, 850), "Следующий выпуск — уже скоро.", font("reg", 40), th["fg"], a4)
    # правило: в конце — ссылка (репозиторий/телеграм) курсивом и синим
    a5 = reveal(t, 2.7, 0.7)
    cards = STYLE.get("cards", {})
    prefix = cards.get("footer_text", "Видео обработано с помощью ИИ:")
    url = cards.get("footer_url", "") or FOOTER_URL
    f_p = font("reg", 30); f_u = font("med-italic", 30)
    txt(d, th, (ML, 960), prefix, f_p, th["mut"], a5)
    xw = ML + d.textlength(prefix, font=f_p) + 16
    txt(d, th, (xw, 960), url, f_u, th["blue"], a5)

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
