#!/usr/bin/env python3
"""Точные стыки сцен для цельного аудио (один запрос Gemini TTS).

Для каждой границы берём кандидатов — все паузы (тишину >= 0.08 с) в
окрестности оценки ±2.5 с. Для каждой паузы проверяем ASR-ом: до реза
должен звучать конец предыдущего абзаца, после — начало нового. Выбираем
лучшего кандидата (по совпадению хвоста/головы и отсутствию «протечки»).
Пишет {"cuts": [0.0, c1, ..., cN]} (N = число сцен)."""
import json, os, re, subprocess, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.environ.get("VIDPROJ_EPISODE", "episodes/01-etl")
C = os.path.abspath(os.environ.get("CONDENSED_DIR", f"{ROOT}/{EP}/work/condensed"))
WHOLE = os.environ.get("WHOLE_WAV", "/tmp/whole.wav")
OFFS = os.environ.get("WHOLE_OFFS", f"{C}/tts/whole_offsets.json")
OUT = os.environ.get("CUTS_JSON", f"{C}/tts/whole_cuts.json")

script = json.load(open(f"{C}/script.json", encoding="utf-8"))
off = json.load(open(OFFS))
scenes = script["scenes"]
starts = {p["scene"]: [] for p in off["paras"]}
for p in off["paras"]:
    starts[p["scene"]].append(p["start"])

with wave.open(WHOLE) as w:
    sr = w.getframerate(); pcm = w.readframes(10**9)
x = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
DUR = len(x) / sr


def toks(s):
    s = s.lower().replace("ё", "е")
    s = re.sub(r"[^а-яa-z0-9]", " ", s)
    return [w for w in s.split() if len(w) >= 2 and not any(ch.isdigit() for ch in w)]


def asr(a, b):
    seg = (np.clip(x[int(a * sr):int(b * sr)], -1, 1) * 32767).astype(np.int16)
    with wave.open("/tmp/_c.wav", "wb") as w2:
        w2.setnchannels(1); w2.setsampwidth(2); w2.setframerate(sr); w2.writeframes(seg.tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-i", "/tmp/_c.wav", "-ar", "16000", "-ac", "1", "/tmp/_c16.wav", "-y"], check=True)
    r = subprocess.run(["curl", "-s", "-m", "60", "-X", "POST", "http://127.0.0.1:45399/v1/audio/transcriptions",
                        "-F", "file=@/tmp/_c16.wav", "-F", "model=parakeet-v3"], capture_output=True, text=True)
    try: return json.loads(r.stdout)["text"]
    except Exception: return ""


hop = int(sr * 0.02)


def gaps_in(a, b, thr=0.035):
    i0 = max(0, int(a * sr)); i1 = min(len(x), int(b * sr))
    seg = x[i0:i1]; n = len(seg) // hop
    if n < 4: return []
    rms = np.sqrt((seg[:n * hop].reshape(n, hop) ** 2).mean(axis=1))
    m = float(rms.max())
    sil = rms < m * thr
    out = []; i = 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            if (j - i) >= 4:
                out.append((i0 / sr + i * 0.02, i0 / sr + j * 0.02))
            i = j
        else: i += 1
    return out


cuts = [0.0]
for k in range(1, len(scenes)):
    b = starts[scenes[k]["id"]][0]
    tail = toks(" ".join(scenes[k - 1]["paras"][-1].split()[-4:]))[-3:]
    head = toks(" ".join(scenes[k]["paras"][0].split()[:5]))[:3]
    SNAP = float(os.environ.get("SNAP", "6.0"))
    cands = gaps_in(max(0.0, b - SNAP), min(DUR, b + SNAP))
    # оставляем паузы >= 0.08 c, добавляем центр
    cands = [((ga + gb) / 2, gb - ga) for ga, gb in cands if (gb - ga) >= 0.07]
    if not cands:
        cands = [(max(0.0, b - 0.2), 0.0)]
    scored = []
    for c, glen in cands:
        bw = toks(asr(c - 2.3, c))
        aw = toks(asr(c, c + 2.3))
        th = sum(1 for w in tail if w in bw) / max(1, len(tail))
        hh = sum(1 for w in head if w in aw) / max(1, len(head))
        leak = sum(1 for w in tail if w in aw) / max(1, len(tail)) + sum(1 for w in head if w in bw) / max(1, len(head))
        score = th + hh - 0.7 * leak
        scored.append((score, c, glen, th, hh, leak))
    # лучший: максимум score, при равенстве — длиннее пауза, потом ближе к b
    scored.sort(key=lambda s: (-round(s[0], 3), -s[2], abs(s[1] - b)))
    best = scored[0]
    # ограничение: не ближе 0.8 c к предыдущему стыку
    c = max(best[1], cuts[-1] + 1.5)
    cuts.append(round(min(c, DUR - 0.5), 3))
    print(f"cut {k:02d} {scenes[k]['id']:18s} asr={b:7.2f} -> {cuts[-1]:7.2f} | кандидатов {len(cands)}, "
          f"score={best[0]:.2f} tail={best[3]:.2f} head={best[4]:.2f} leak={best[5]:.2f} пауза={best[2]:.2f}с "
          f"(хвост {' '.join(tail)} | голова {' '.join(head)})", flush=True)

cuts.append(round(DUR, 3))
json.dump({"cuts": cuts}, open(OUT, "w"), indent=1)
print("saved", OUT, flush=True)
