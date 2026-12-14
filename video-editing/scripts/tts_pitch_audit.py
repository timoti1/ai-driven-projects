#!/usr/bin/env python3
"""Pitch-audit для зафиксированного голоса: higgs-клон иногда «уплывает»
по полу/тембру между предложениями. Скрипт меряет F0 каждого кэш-файла
и пересинтезирует вылетевшие за [F0_MIN, F0_MAX] тейки, оставляя ближайший
к целевому F0 (мужской ~91 Гц).

Env: TTS_API, CONDENSED_DIR, VOICE, TAG, TTS_TEMP, TTS_TOP_P, TTS_TOP_K,
     TTS_MAX_TOKENS, F0_TARGET (91), F0_MIN (70), F0_MAX (140).
Запускать ПОСЛЕ full_narration_voice.py, пока TTS-сервер ещё жив.
"""
import json, os, re, time, wave, io, shutil, subprocess, hashlib, urllib.request
import numpy as np

API = os.environ.get("TTS_API", "http://127.0.0.1:45398/v1/audio/speech")
C = os.path.abspath(os.environ.get("CONDENSED_DIR",
    "/media/timoti/Storage/Work/vidproj/episodes/01-etl/work/condensed"))
VOICE = os.environ.get("VOICE", "higgs_lecteur3")
TAG = os.environ.get("TAG", "lecteur3")
TEMP = os.environ.get("TTS_TEMP", "")
TOPP = os.environ.get("TTS_TOP_P", "")
TOPK = os.environ.get("TTS_TOP_K", "")
MAXT = os.environ.get("TTS_MAX_TOKENS", "4096")
F0_T = float(os.environ.get("F0_TARGET", "91"))
F0_MIN = float(os.environ.get("F0_MIN", "70"))
F0_MAX = float(os.environ.get("F0_MAX", "140"))
SR = 16000


def pitch_hz(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR),
                          "-ac", "1", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    f0s = []
    for i in range(0, len(x) - SR // 2, SR // 4):
        seg = x[i:i + SR // 2]
        if np.sqrt((seg ** 2).mean()) < 0.02:
            continue
        seg = seg - seg.mean()
        ac = np.correlate(seg, seg, "full")[len(seg) - 1:]
        lo, hi = int(SR / 350), int(SR / 60)
        if len(ac) <= hi:
            continue
        lag = lo + int(np.argmax(ac[lo:hi]))
        if ac[lag] > 0.3 * ac[0]:
            f0s.append(SR / lag)
    return float(np.median(f0s)) if f0s else 0.0


_TAKE_SEQ = 0


def synth(text, maxt=None):
    global _TAKE_SEQ
    _TAKE_SEQ += 1
    take_path = f"/tmp/_audit_take_{_TAKE_SEQ}.wav"
    mt = int(maxt or MAXT or 4096)
    req = {"model": "higgs", "voice": VOICE, "input": text,
           "max_tokens": mt, "response_format": "wav"}
    if TEMP:
        req["temperature"] = float(TEMP)
    if TOPP:
        req["top_p"] = float(TOPP)
    if TOPK:
        req["top_k"] = int(TOPK)
    body = json.dumps(req).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request(API, data=body,
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=600) as r:
                pcm_bytes = r.read()
            with wave.open(io.BytesIO(pcm_bytes)) as w:
                sr = w.getframerate()
                pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
            if sr != 48000:
                n_old = len(pcm); n_new = int(n_old * 48000 / sr)
                idx = np.linspace(0, n_old - 1, n_new)
                lo = np.floor(idx).astype(int); hi = np.minimum(lo + 1, n_old - 1)
                frac = (idx - lo).astype(np.float32)
                pcm = np.clip(pcm[lo] * (1 - frac) + pcm[hi] * frac,
                              -32768, 32767).astype(np.int16)
            with wave.open(take_path, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000)
                w.writeframes(pcm.tobytes())
            return take_path
        except Exception as e:
            print(f"  retry {attempt+1}: {str(e)[:80]}", flush=True)
            time.sleep(4)
    return None


def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    # та же фонетическая подстановка аббревиатур, что и в full_narration_voice
    def spoken(t):
        t = re.sub(r"\bETL\b", "И-ти-эль", t)
        t = re.sub(r"\bELT\b", "И-эл-ти", t)
        return t
    sents = []
    for sc in script["scenes"]:
        for p in sc["paras"]:
            for s in [x for x in re.split(r"(?<=[.!?…])\s+", p.strip()) if x]:
                sents.append(spoken(s))
    uniq = list(dict.fromkeys(sents))
    key_ver = os.environ.get("KEY_VER", "3")
    fixed = bad = 0
    for s in uniq:
        if key_ver == "1":
            key = hashlib.md5(f"lib|{VOICE}|{s}".encode()).hexdigest()[:12]
        else:
            key = hashlib.md5(f"lib|{VOICE}|{TEMP}|{TOPP}|{TOPK}|{MAXT}|{s}"
                              .encode()).hexdigest()[:12]
        f = f"{C}/tts/sent_{TAG}_{key}.wav"
        if not os.path.exists(f):
            continue
        with wave.open(f) as w:
            dur = w.getnframes() / w.getframerate()
        m = pitch_hz(f)
        # валидация по длительности: нормальный тейк ~0.06-0.15 с/символ
        exp_lo = max(1.0, len(s) * 0.03)
        exp_hi = min(90.0, len(s) * 0.25)
        dur_bad = not (exp_lo <= dur <= exp_hi)
        pitch_bad = not (F0_MIN <= m <= F0_MAX)
        if not dur_bad and not pitch_bad:
            continue
        bad += 1
        print(f"OUTLIER {m:5.1f} Hz, {dur:6.1f}s: {s[:60]}", flush=True)
        best, bestd, bestp = None, 1e9, 0.0
        for mt in (MAXT, "8192", "16384"):
            take = synth(s, mt)
            if not take:
                continue
            t = pitch_hz(take)
            with wave.open(take) as w:
                td = w.getnframes() / w.getframerate()
            if t <= 0 or td < exp_lo * 0.8 or td > exp_hi * 1.5 or td > 90:
                continue  # тихий/битый/урезанный/раздутый тейк не кандидат
            if abs(t - F0_T) < bestd:
                bestd, best, bestp = abs(t - F0_T), take, t
            if F0_MIN <= t <= F0_MAX and abs(t - F0_T) < 12:
                best, bestp = take, t
                break
        # заменять, если исходник бит по длительности или новый тейк в диапазоне
        if best and (dur_bad or F0_MIN <= bestp <= F0_MAX):
            shutil.move(best, f)
            fixed += 1
            print(f"  fixed -> {bestp:.1f} Hz", flush=True)
        else:
            print(f"  NOT FIXED (best {bestp:.1f} Hz)", flush=True)
    print(f"AUDIT DONE: {len(uniq)} sentences, outliers {bad}, fixed {fixed}")


if __name__ == "__main__":
    main()