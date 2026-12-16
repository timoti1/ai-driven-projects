#!/usr/bin/env python3
"""Выравнивание аудио, синтезированного ОДНИМ запросом (Gemini TTS), по абзацам:
грубая разметка окнами ASR (монотонное присвоение абзацам) + бисекция границ.
"""
import json, os, re, subprocess, wave
import numpy as np, librosa

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.environ.get("VIDPROJ_EPISODE", "episodes/01-etl")
C = os.path.abspath(os.environ.get("CONDENSED_DIR", f"{ROOT}/{EP}/work/condensed"))
WHOLE = os.environ.get("WHOLE_WAV", "/tmp/whole.wav")
OUT = os.environ.get("ALIGN_OUT", f"{C}/tts/whole_offsets.json")

script = json.load(open(f"{C}/script.json", encoding="utf-8"))
paras = []
for sc in script["scenes"]:
    for i, p in enumerate(sc["paras"]):
        paras.append((sc["id"], i, p))
NP = len(paras)

with wave.open(WHOLE) as w:
    sr = w.getframerate(); pcm = w.readframes(10**9)
x = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
DUR = len(x) / sr
y16 = librosa.resample(x, orig_sr=sr, target_sr=16000)

def norm(t):
    t = t.lower().replace("ё", "е")
    t = re.sub(r"[^а-яa-z0-9 ]", " ", t)
    return set(t.split())

WORDS = [norm(p) for _, _, p in paras]

def asr(t0, t1):
    seg = (np.clip(y16[int(t0*16000):int(t1*16000)], -1, 1) * 32767).astype(np.int16)
    with wave.open("/tmp/_w.wav", "wb") as w2:
        w2.setnchannels(1); w2.setsampwidth(2); w2.setframerate(16000); w2.writeframes(seg.tobytes())
    r = subprocess.run(["curl", "-s", "-m", "60", "-X", "POST",
        "http://127.0.0.1:45399/v1/audio/transcriptions",
        "-F", "file=@/tmp/_w.wav", "-F", "model=parakeet-v3"], capture_output=True, text=True)
    try: return json.loads(r.stdout)["text"]
    except Exception: return ""

def score(txt, i):
    wt = norm(txt)
    if len(wt) < 2: return 0.0
    return len(wt & WORDS[i]) / len(wt)

# --- 1) густая выборка окон
STEP = 1.5; WIN = 2.0
samples = []
t = 0.0
while t < DUR - 0.4:
    txt = asr(t, min(DUR, t + WIN))
    sc = [score(txt, i) for i in range(NP)]
    best = int(np.argmax(sc)); bs = sc[best]
    samples.append((t, best, bs))
    t += STEP
print(f"окон {len(samples)}", flush=True)

# --- 2) монотонное присвоение абзацев
assign = [-1] * len(samples)
cur = 0
for k, (t, b, s) in enumerate(samples):
    if s < 0.35: continue
    # допускаем только вперёд и не дальше чем +4 абзаца
    if b >= cur and b <= cur + 4:
        cur = b
        assign[k] = b

# границы: last sample of para i, first of para i+1
starts = [0.0] * NP
prev_t = 0.0
for i in range(1, NP):
    idx_prev = [k for k, a in enumerate(assign) if a == i - 1]
    idx_next = [k for k, a in enumerate(assign) if a == i]
    if not idx_next:
        starts[i] = min(DUR - 0.5, prev_t + 1.0)
        prev_t = starts[i]; continue
    t0 = samples[idx_next[0] - 1][0] if idx_next[0] > 0 else prev_t
    t1 = samples[idx_next[0]][0] + WIN
    lo, hi = t0, min(DUR, t1)
    for _ in range(5):
        mid = (lo + hi) / 2
        txt = asr(mid, min(DUR, mid + 1.3))
        ok_next = score(txt, i) >= max(0.3, max(score(txt, j) for j in (i - 1, i)))
        if ok_next: hi = mid
        else: lo = mid
    starts[i] = max(prev_t + 0.2, hi)
    prev_t = starts[i]

out = {"dur": DUR, "paras": []}
for (sid, pidx, p), st in zip(paras, starts):
    out["paras"].append({"scene": sid, "idx": pidx, "start": round(st, 3)})
json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
print("первые 8 стартов:", [round(v, 1) for v in starts[:8]])
print("последние 5:", [round(v, 1) for v in starts[-5:]], "из", round(DUR, 1))
print("saved", OUT)
