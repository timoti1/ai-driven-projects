#!/usr/bin/env python3
"""main_cards_v2.py — заставки для ОСНОВНОГО (длинного) видео в стиле v2:
  intro_v2.mp4     6.0с  тёмная:  «Теоретическая часть NN» + подтемы
  contents_v2.mp4  8.5с  светлая: «Содержимое выпуска» — темы с таймкодами
  outro_v2.mp4     9.0с  тёмная:  как финал condensed-выпуска
Плюс сборка final_v2.mp4 = intro_v2 + contents_v2 + content.mp4 + outro_v2
(потоковая склейка -c copy, без перекодирования лекции).

ENV: VIDPROJ_EPISODE=episodes/01-etl  (или 01-etl)
"""
import json, math, os, re, subprocess
from PIL import Image, ImageDraw, ImageFont

V = "/media/timoti/Storage/Work/vidproj"
EP = os.environ.get("VIDPROJ_EPISODE", "01-etl").rstrip("/")
EP_ID = os.path.basename(EP)
EPDIR = f"{V}/episodes/{EP_ID}" if not EP.startswith("/") else EP
EPDIR = f"{V}/{EP}" if os.path.isdir(f"{V}/{EP}") else EPDIR
C = f"{EPDIR}/work/condensed"
R = f"{EPDIR}/render"

W, H, FPS = 1920, 1080, 25
ML = MR = 112
STYLE = json.load(open(f"{V}/style.json", encoding="utf-8"))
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
def ease_out(p): p = clamp01(p); return 1 - (1 - p) ** 3
def reveal(t, t0, dur=0.5): return ease_out((t - t0) / dur)
def mix(a, b, f): return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))
def txt(d, th, xy, s, fnt, col, alpha=1.0, anchor="la"):
    if alpha > 0.01:
        d.text(xy, s, font=fnt, fill=mix(th["bg"], col, alpha), anchor=anchor)

def header(d, th, meta, t, D):
    d.rectangle((ML, 76, ML + 28, 92), fill=th["acc"])
    txt(d, th, (ML + 44, 70), "LearnToCode", font("bold", 30), th["fg"])
    txt(d, th, (W - MR, 74), meta, font("reg", 28), th["mut"], anchor="ra")
    d.rectangle((ML, 117, W - MR, 120), fill=th["line"])
    fw = int((W - ML - MR) * clamp01(t / D))
    if fw > 0:
        d.rectangle((ML, 116, ML + fw, 121), fill=th["acc"])

def title_typer(d, th, s, t):
    shown = s if t >= 1.0 else s[:int(len(s) * clamp01((t - 0.1) / 0.9))]
    d.text((ML, 168), shown, font=font("bold", 96), fill=th["fg"])


def episode_meta():
    num = 1
    try: num = int(EP_ID.split("-")[0])
    except Exception: pass
    title = ""
    for p in (f"{EPDIR}/work/publish_payload.json", f"{C}/../publish_payload.json"):
        if os.path.exists(p):
            try:
                title = (json.load(open(p, encoding="utf-8")).get("title") or "").strip()
            except Exception: pass
            if title: break
    ordw = {1:"Первый",2:"Второй",3:"Третий",4:"Четвёртый",5:"Пятый",6:"Шестой",7:"Седьмой",
            8:"Восьмой",9:"Девятый",10:"Десятый",11:"Одиннадцатый",12:"Двенадцатый"}.get(num, f"{num}-й")
    return num, ordw, title


def split_title(raw):
    """(первая строка 'Теоретическая часть NN', [подтемы без точек])"""
    t = " ".join(raw.split())
    t = re.sub(r"(?<=[A-Za-zА-Яа-я0-9])-\s+(?=[a-zа-яё])", "-", t)
    m = re.match(r"(?i)\s*(теоретическая|практическая)\s*часть\s*[-–—:]?\s*(\d+)\s*[.]?\s*(.*)$", t)
    if not m:
        return raw.strip(), []
    part = "Теоретическая" if m.group(1).lower().startswith("теор") else "Практическая"
    first = f"{part} часть {m.group(2)}"
    items = []
    for sent in re.split(r"(?<=\S)\.\s+", m.group(3)) if False else re.split(r"(?<=\.)\s+", m.group(3)):
        s = sent.strip().rstrip(".").strip()
        if s: items.append(s)
    return first, items


def fmt_ts(sec):
    sec = int(round(sec))
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


# ---------- карточки ----------
def card_intro(d, th, t, D, meta):
    num, ordw, yt = meta
    first, items = split_title(yt)
    header(d, th, f"выпуск {num:02d}", t, D)
    a = reveal(t, 0.15, 0.8)
    txt(d, th, (ML, 300), first, font("bold", 88), th["fg"], a)
    yy = 440
    for i, it in enumerate(items):
        ai = reveal(t, 0.8 + 0.35 * i, 0.6)
        txt(d, th, (ML + 96, yy), " - " + it, font("bold", 52), th["acc"], ai)
        yy += 80
    a2 = reveal(t, 0.6 + 0.35 * max(1, len(items)), 0.7)
    txt(d, th, (ML, 860), "полная лекция · оригинальный голос автора", font("reg", 32), th["mut"], a2)

def card_contents(d, th, t, D, meta, topics):
    num, ordw, yt = meta
    header(d, th, f"выпуск {num:02d}", t, D)
    title_typer(d, th, "Содержимое выпуска", t)
    n = len(topics)
    ncol = 1 if n <= 12 else 2
    per = math.ceil(n / ncol)
    y0, y1 = 320, 1000
    step = min(70.0, (y1 - y0) / max(per, 1))
    fs = int(max(20, min(34, step * 0.52)))
    f_tc = font("bold", fs)
    f_tx = font("reg", fs)
    colw = (W - 2 * ML - (60 if ncol > 1 else 0)) // ncol
    tcw = int(max(96, step * 2.4)) if fs < 30 else int(max(110, step * 2.2))
    for i, tp in enumerate(topics):
        ci, ri = divmod(i, per)
        x0 = ML + ci * (colw + 60)
        y = y0 + ri * step
        t0 = 0.35 + i * min(0.11, 4.6 / max(n, 1))
        a = reveal(t, t0, 0.45)
        dy = int(8 * (1 - a))
        if a > 0.01:
            txt(d, th, (x0, y + dy), fmt_ts(tp["start"]), f_tc, th["acc"], a)
            txt(d, th, (x0 + tcw, y + dy), tp["title"], f_tx, th["fg"], a)
            d.rectangle((x0, y + step - 12, x0 + int(colw * 0.92), y + step - 11),
                        fill=mix(th["bg"], th["line"], 0.7 * a))

def card_outro(d, th, t, D, meta):
    num, ordw, yt = meta
    first, items = split_title(yt)
    a1 = reveal(t, 0.2, 0.7)
    txt(d, th, (ML, 140), "Спасибо за просмотр.", font("bold", 70), th["fg"], a1)
    a3 = reveal(t, 0.9, 0.7)
    size1 = 76
    for size1 in (80, 74, 68, 62, 56, 50):
        f_t = font("bold", size1)
        if d.textlength(first, font=f_t) <= W - ML - MR:
            break
    size2 = int(round(size1 * 0.70 / 2)) * 2
    for size2 in range(size2, 30, -2):
        f_i = font("bold", size2)
        if all(d.textlength(" - " + x, font=f_i) <= W - ML - MR - 96 for x in items):
            break
    f_i = font("bold", size2); f_t = font("bold", size1)
    yy = 300
    txt(d, th, (ML, yy), first, f_t, th["acc"], a3)
    yy += int(size1 * 1.24)
    for it in items:
        txt(d, th, (ML + 96, yy), " - " + it, f_i, th["acc"], a3)
        yy += int(size2 * 1.30)
    a4 = reveal(t, 2.1, 0.7)
    txt(d, th, (ML, 850), "Следующий выпуск — уже скоро.", font("reg", 40), th["fg"], a4)
    a5 = reveal(t, 2.7, 0.7)
    cards = STYLE.get("cards", {})
    prefix = cards.get("footer_text", "Видео обработано с помощью ИИ:")
    url = cards.get("footer_url", "")
    f_p = font("reg", 30); f_u = font("med-italic", 30)
    txt(d, th, (ML, 960), prefix, f_p, th["mut"], a5)
    txt(d, th, (ML + d.textlength(prefix, font=f_p) + 16, 960), url, f_u, th["blue"], a5)


def make_card(path, dur, draw_fn, th):
    out = path + ".mp4"
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
           "-vf", "format=nv12,hwupload",
           "-c:v", "h264_vaapi", "-vaapi_device", "/dev/dri/renderD128",
           "-global_quality", "20", "-g", str(FPS * 2),
           "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2",
           "-t", str(dur), out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    n = round(dur * FPS)
    for i in range(n):
        t = i / FPS
        img = Image.new("RGB", (W, H), th["bg"]); dd = ImageDraw.Draw(img)
        draw_fn(dd, th, t, dur)
        p.stdin.write(img.tobytes())
    p.stdin.close()
    err = p.stderr.read().decode(); p.wait()
    if p.returncode != 0:
        raise RuntimeError(f"{out}: {err[-600:]}")
    print("done", out)
    return out


def main():
    meta = episode_meta()
    topics = json.load(open(f"{EPDIR}/edit/topics_edited.json", encoding="utf-8"))["topics"]
    intro = make_card(f"{R}/intro_v2", 6.0, lambda d, th, t, D: card_intro(d, th, t, D, meta), DARK)
    contents = make_card(f"{R}/contents_v2", 8.5, lambda d, th, t, D: card_contents(d, th, t, D, meta, topics), LIGHT)
    outro = make_card(f"{R}/outro_v2", 9.0, lambda d, th, t, D: card_outro(d, th, t, D, meta), DARK)
    content = f"{R}/content.mp4"
    lst = f"{R}/concat_v2.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in (intro, contents, content, outro)))
    final = f"{R}/final_v2.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c", "copy", "-movflags", "+faststart", final], check=True)
    d = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", final], capture_output=True, text=True).stdout.strip()
    print(f"FINAL_V2: {final} duration={d}s")


if __name__ == "__main__":
    main()
