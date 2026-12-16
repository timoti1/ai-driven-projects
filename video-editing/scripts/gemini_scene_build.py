#!/usr/bin/env python3
"""Озвучка сцены одним запросом Gemini 3.8 Flash-Lite TTS (OpenCode API) —
один тембр на всю сцену. Границы абзацев восстанавливаются по паузам.

Пишет scene_{id}.wav (48к) и narration_meta.json в tts/full_gemini_scenes/.
"""
import json, os, re, wave, hashlib, subprocess, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.environ.get("VIDPROJ_EPISODE", "episodes/01-etl")
C = os.path.abspath(os.environ.get("CONDENSED_DIR", f"{ROOT}/{EP}/work/condensed"))
OUTDIR = f"{C}/tts/full_gemini_scenes"
os.makedirs(OUTDIR, exist_ok=True)
KEY, ORG = open("/tmp/key.txt").read().split("\n")[:2]
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash-lite-tts")
VOICE = os.environ.get("VOICE", "Kore")
TEMPO = 1.25
SENT_GAP = 0.85
PARA_GAP = 1.0
EQ = ("highpass=f=70,equalizer=f=3000:t=h:w=0.5:g=5,"
      "equalizer=f=5500:t=q:w=1.0:g=3,volume=2.0dB,alimiter=limit=0.89")
SR = 48000
LEAD = 0.35


def gemini(text):
    body = json.dumps({"model": MODEL, "input": text, "voice": VOICE,
                       "response_format": "wav"}, ensure_ascii=False)
    tmp = "/tmp/_gs.wav"
    for att in range(3):
        r = subprocess.run(["curl", "-s", "-m", "600", "-o", tmp, "-w", "%{http_code}",
            "-X", "POST", "https://opencode.ai/inference/openai/v1/audio/speech",
            "-H", f"Authorization: Bearer {KEY}", "-H", f"x-opencode-org-id: {ORG}",
            "-H", "Content-Type: application/json", "-H", "Accept: */*",
            "-d", body], capture_output=True, text=True)
        if r.stdout.strip() == "200":
            with wave.open(tmp) as w:
                sr = w.getframerate()
                pcm = np.frombuffer(w.readframes(10**9), dtype=np.int16)
            return sr, pcm
        print("  gemini retry", r.stdout.strip(), flush=True)
    raise RuntimeError("gemini failed")


def to48(pcm, sr):
    x = pcm.astype(np.float32) / 32768.0
    if sr != SR:
        n = int(len(x) * SR / sr)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    return x


def split_sents(text):
    return [s for s in re.split(r"(?<=[.!?…])\s+", text.strip()) if s]


def para_offsets_from_audio(x, paras, sr=SR):
    """Границы абзацев: по паузам в аудио; число сегментов сопоставляем
    с числом предложений (эвристика + пропорциональный фолбэк)."""
    hop = int(0.02 * sr)
    nfr = len(x) // hop
    rms = np.array([np.sqrt((x[i*hop:(i+1)*hop] ** 2).mean() + 1e-12) for i in range(nfr)])
    thr = max(0.003, float(np.median(rms)) * 0.08)
    voiced = rms > thr
    segs = []
    i = 0
    while i < nfr:
        if voiced[i]:
            j = i
            while j < nfr and (voiced[j] or (j + 1 < nfr and voiced[j+1]) or (j+2 < nfr and voiced[j+2])):
                j += 1
            segs.append((i*hop/sr, j*hop/sr)); i = j
        else:
            i += 1
    sents_all = [s for p in paras for s in split_sents(p)]
    cuts = []
    pos = 0
    for p in paras[:-1]:
        pos += len(split_sents(p))
        cuts.append(pos)
    # цель: начало предложения № cuts[k] → ищем ближайшую паузу (конец сегмента)
    if len(segs) == len(sents_all):
        return [0.0] + [segs[c][0] for c in cuts]
    # эвристика: паузы, близкие к ожидаемым пропорциональным точкам
    total_chars = sum(len(s) for s in sents_all)
    out = [0.0]
    cum = 0
    speech_end = segs[-1][1] if segs else len(x)/sr
    for p in paras[:-1]:
        cum += len(p)
        want = speech_end * cum / total_chars
        # ближайшая граница сегмента к want (но монотонно)
        best = min(segs, key=lambda ab: abs(ab[0] - want))[0] if segs else want
        out.append(max(out[-1] + 0.5, best))
    return out


def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    meta = {"engine": f"opencode:{MODEL}", "voice": VOICE, "tag": "gemini_scenes", "scenes": []}
    total = 0.0
    for sc in script["scenes"]:
        text = " ".join(sc["paras"])
        key = hashlib.md5(text.encode()).hexdigest()[:12]
        cache_wav = f"{OUTDIR}/raw_{sc['id']}_{key}.wav"
        cache_meta = f"{OUTDIR}/raw_{sc['id']}_{key}.json"
        if os.path.exists(cache_wav) and os.path.exists(cache_meta):
            print(f"{sc['id']}: cached", flush=True)
            raw = json.load(open(cache_meta))
        else:
            print(f"{sc['id']}: gemini {len(text)} симв.", flush=True)
            sr, pcm = gemini(text)
            x = to48(pcm, sr)
            # сохраняем сырьё 48к как float32 через wav int16
            with wave.open(cache_wav, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
                w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
            offs = para_offsets_from_audio(x, sc["paras"])
            raw = {"dur": len(x) / SR, "para_offsets_raw": offs, "n_paras": len(sc["paras"])}
            json.dump(raw, open(cache_meta, "w"), ensure_ascii=False)
        # мастеринг сцены: atempo 1.25 + EQ + loudnorm 2 pass
        rep = f"/tmp/_gs_{sc['id']}.wav"
        final = f"{OUTDIR}/scene_{sc['id']}.wav"
        # склеиваем паузы абзацев? Gemini уже даёт паузы; добавляем только PARA/SENT gaps при расчёте offsets
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", cache_wav,
                        "-af", f"atempo={TEMPO},{EQ},loudnorm=I=-16:TP=-1.5:LRA=11",
                        "-ar", str(SR), "-ac", "1", final], check=True)
        dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                                    "-of","csv=p=0", final], capture_output=True, text=True).stdout)
        offs = [round(o / TEMPO, 3) for o in raw["para_offsets_raw"]]
        meta["scenes"].append({"id": sc["id"], "wav": final, "duration": dur,
                               "para_offsets": offs, "n_paras": len(sc["paras"])})
        total += dur
        print(f"  {sc['id']}: {dur:.1f}s offsets {offs}", flush=True)
    meta["total"] = total
    json.dump(meta, open(f"{OUTDIR}/narration_meta.json", "w"), ensure_ascii=False, indent=1)
    print(f"TOTAL {total:.1f}s = {total/60:.1f} min")


if __name__ == "__main__":
    main()
