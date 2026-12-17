#!/usr/bin/env python3
"""Режет цельное аудио (один запрос Gemini TTS) на сцены по выравниванию
(whole_offsets.json), применяет мастеринг сцены (atempo 1.25, EQ, loudnorm
2-pass) и пишет narration_meta.json."""
import json, os, subprocess, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.environ.get("VIDPROJ_EPISODE", "episodes/01-etl")
C = os.path.abspath(os.environ.get("CONDENSED_DIR", f"{ROOT}/{EP}/work/condensed"))
WHOLE = os.environ.get("WHOLE_WAV", "/tmp/whole.wav")
OFFS = os.environ.get("WHOLE_OFFS", f"{C}/tts/whole_offsets.json")
OUT = os.environ.get("WHOLE_OUT", f"{C}/tts/full_gemini_whole")
VTAG = os.environ.get("VOICE_TAG", "gemini_whole")
VNAME = os.environ.get("VOICE_NAME", "Kore")
os.makedirs(OUT, exist_ok=True)
TEMPO = float(os.environ.get("TEMPO", "1.15"))
EQ = ("highpass=f=70,equalizer=f=3000:t=h:w=0.5:g=5,"
      "equalizer=f=5500:t=q:w=1.0:g=3,volume=2.0dB,alimiter=limit=0.89")
PRE = 0.25
SNAP = 1.8  # с: искать паузу для стыка сцен в пределах ±SNAP от границы абзаца

script = json.load(open(f"{C}/script.json", encoding="utf-8"))
off = json.load(open(OFFS))
starts = {p["scene"]: [] for p in off["paras"]}
for p in off["paras"]:
    starts[p["scene"]].append(p["start"])
# first start of each scene in order
scenes = script["scenes"]
first = [starts[sc["id"]][0] for sc in scenes] + [off["dur"]]
with wave.open(WHOLE) as w:
    sr = w.getframerate(); pcm = w.readframes(10**9)
x16 = np.frombuffer(pcm, dtype=np.int16)


def _snap_cuts():
    """Сдвигает стыки сцен в середину ближайшей паузы (тишины): иначе
    граница абзаца из ASR-выравнивания может попасть в середину слова и на
    смене кадра слово обрезается/двоится. Каждая пауза >= 0.10 с."""
    hop = int(sr * 0.02)
    n = len(x16) // hop
    rms = np.sqrt((x16[:n * hop].reshape(n, hop).astype(np.float32) ** 2).mean(axis=1))
    thr = max(1.0, float(rms.max()) * 0.02)
    sil = rms < thr
    cuts = [0.0]
    prev_a = 0.0
    for k in range(1, len(scenes)):
        b = first[k]
        bi = int(b / 0.02)
        lo = max(0, bi - int(SNAP / 0.02))
        hi = min(n, bi + int(SNAP / 0.02))
        best = None
        i = lo
        while i < hi:
            if sil[i]:
                j = i
                while j < hi and sil[j]:
                    j += 1
                if (j - i) >= 5:  # пауза >= 0.10 с
                    mid = (i + j) // 2
                    d = abs(mid - bi)
                    if best is None or d < best[0]:
                        best = (d, mid * 0.02)
                i = j
            else:
                i += 1
        c = best[1] if best is not None else b
        c = max(c, prev_a + 0.8)
        print(f"  cut {k:02d} {scenes[k]['id']:18s} asr={b:7.2f} -> cut={c:7.2f} "
              f"(сдвиг {c - b:+.2f}с, {'пауза' if best is not None else 'БЕЗ ПАУЗЫ'})", flush=True)
        cuts.append(c)
        prev_a = c
    cuts.append(float(len(x16)) / sr)
    return cuts


cuts = _snap_cuts()
if os.environ.get("CUTS_JSON") and os.path.exists(os.environ["CUTS_JSON"]):
    cuts = json.load(open(os.environ["CUTS_JSON"]))["cuts"]
    cuts[0] = 0.0
    print("using CUTS_JSON:", os.environ["CUTS_JSON"], flush=True)
meta = {"engine": "opencode:gemini-3.8-flash-lite-tts", "voice": VNAME,
        "tag": VTAG, "scenes": []}
total = 0.0
for k, sc in enumerate(scenes):
    a = cuts[k]
    b = cuts[k + 1]
    seg = x16[int(a*sr):int(b*sr)]
    raw = f"{OUT}/raw_{sc['id']}.wav"
    with wave.open(raw, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(seg.tobytes())
    # пасс 1: замер
    final_raw = f"{OUT}/scene_{sc['id']}.wav"
    # two-pass loudnorm
    import re as _re
    p1 = subprocess.run(["ffmpeg","-hide_banner","-i",raw,"-af",
        f"atempo={TEMPO},{EQ},loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
        "-f","null","-"], capture_output=True, text=True)
    try:
        m = json.loads(p1.stderr[p1.stderr.rindex("{"):])
        af = (f"atempo={TEMPO},{EQ},loudnorm=I=-16:TP=-1.5:LRA=11:"
              f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
              f"offset={m['target_offset']}:linear=true")
    except Exception:
        af = f"atempo={TEMPO},{EQ},loudnorm=I=-16:TP=-1.5:LRA=11"
    subprocess.run(["ffmpeg","-y","-v","error","-i",raw,"-af",af,
                    "-ar","48000","-ac","1",final_raw], check=True)
    os.remove(raw)
    dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration",
                                "-of","csv=p=0",final_raw], capture_output=True, text=True).stdout)
    offs = [round(max(0.0, (s - a) / TEMPO), 3) for s in starts[sc["id"]]]
    meta["scenes"].append({"id": sc["id"], "wav": final_raw, "duration": dur,
                           "para_offsets": offs, "n_paras": len(sc["paras"])})
    total += dur
    print(f"{sc['id']:18s} {dur:5.1f}s offs {offs}", flush=True)
meta["total"] = total
json.dump(meta, open(f"{OUT}/narration_meta.json","w"), ensure_ascii=False, indent=1)
print(f"TOTAL {total:.1f}s = {total/60:.1f} min")
