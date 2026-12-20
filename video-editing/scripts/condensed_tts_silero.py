#!/usr/bin/env python3
"""Condensed-episode TTS via Silero v5 CIS (natural dictor voices, auto-stress).

Replaces the VoxCPM zero-shot clone for episodes where clarity matters more
than voice identity. Per-sentence synthesis with explicit pauses:
  - SENT_GAP between sentences inside a paragraph (~0.35 s)
  - PARA_GAP after each paragraph (~0.9 s)
para_offsets in narration_meta.json mark the true start of every paragraph,
so scene animation stays synced to speech.

Config lives in script.json:  "tts": {"engine": "silero", "speaker": "ru_dmitriy"}
"""
import json, os, re, time, wave, hashlib
import numpy as np

V = os.environ.get("VIDPROJ_ROOT", "/media/timoti/Storage/Work/vidproj")
EP = os.environ.get("VIDPROJ_EPISODE", "01-etl")
C = f"{V}/episodes/{EP}/work/condensed"
SR = 48000
SENT_GAP = 0.35
PARA_GAP = 0.9


def split_sentences(text):
    parts = re.split(r"(?<=[.!?…])\s+", text.strip())
    return [p for p in parts if p]


def synth_sentence(model, text, speaker, cache_dir):
    key = hashlib.md5((text + speaker).encode()).hexdigest()[:12]
    path = f"{cache_dir}/sil_{key}.wav"
    if os.path.exists(path):
        with wave.open(path) as w:
            return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16), \
                   w.getnframes() / SR
    audio = model.apply_tts(text=text, speaker=speaker, sample_rate=SR,
                            put_accent=True, put_stress_homo=True)
    a = np.asarray(audio, dtype=np.float32)
    pcm = (np.clip(a, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return pcm, len(pcm) / SR


def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    tts_cfg = script.get("tts", {})
    speaker = tts_cfg.get("speaker", "ru_dmitriy")
    cache_dir = f"{C}/tts"
    os.makedirs(cache_dir, exist_ok=True)

    from silero import silero_tts
    t0 = time.time()
    model, _ = silero_tts(language="ru", speaker="v5_cis_base")
    print(f"model loaded ({time.time()-t0:.0f}s), voice={speaker}")

    meta = {"engine": "silero", "speaker": speaker, "scenes": []}
    total_t = 0.0
    for s in script["scenes"]:
        chunks, offs, t = [], [], 0.0
        for i, para in enumerate(s["paras"]):
            offs.append(round(t, 3))
            for si, sent in enumerate(split_sentences(para)):
                pcm, dur = synth_sentence(model, sent, speaker, cache_dir)
                chunks.append(pcm)
                t += dur
                if si < len(split_sentences(para)) - 1:
                    chunks.append(np.zeros(int(SENT_GAP * SR), dtype=np.int16))
                    t += SENT_GAP
            chunks.append(np.zeros(int(PARA_GAP * SR), dtype=np.int16))
            t += PARA_GAP
        scene_wav = f"{cache_dir}/scene_{s['id']}.wav"
        with wave.open(scene_wav, "wb") as out:
            out.setnchannels(2); out.setsampwidth(2); out.setframerate(SR)
            for c in chunks:
                stereo = np.repeat(c.reshape(-1, 1), 2, axis=1).ravel()
                out.writeframes(stereo.tobytes())
        meta["scenes"].append({"id": s["id"], "wav": scene_wav,
                               "duration": round(t, 3),
                               "para_offsets": offs,
                               "n_paras": len(s["paras"])})
        total_t += t
        print(f"scene {s['id']}: {t:.1f}s")
    meta["total"] = round(total_t, 2)
    json.dump(meta, open(f"{C}/narration_meta.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"TOTAL narration: {total_t:.1f}s = {total_t/60:.1f} min")


if __name__ == "__main__":
    main()
