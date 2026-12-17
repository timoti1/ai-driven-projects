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
x = np.frombuffer(pcm, dtype=np.int16)
meta = {"engine": "opencode:gemini-3.8-flash-lite-tts", "voice": VNAME,
        "tag": VTAG, "scenes": []}
total = 0.0
for k, sc in enumerate(scenes):
    a = max(0.0, first[k] - PRE)
    b = min(off["dur"], max(first[k+1] - PRE, first[k+1]))
    seg = x[int(a*sr):int(b*sr)]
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
    offs = [round((s - a) / TEMPO, 3) for s in starts[sc["id"]]]
    meta["scenes"].append({"id": sc["id"], "wav": final_raw, "duration": dur,
                           "para_offsets": offs, "n_paras": len(sc["paras"])})
    total += dur
    print(f"{sc['id']:18s} {dur:5.1f}s offs {offs}", flush=True)
meta["total"] = total
json.dump(meta, open(f"{OUT}/narration_meta.json","w"), ensure_ascii=False, indent=1)
print(f"TOTAL {total:.1f}s = {total/60:.1f} min")
