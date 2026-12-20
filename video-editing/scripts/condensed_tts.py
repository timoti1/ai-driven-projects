#!/usr/bin/env python3
"""
condensed_tts.py -- synthesize the condensed-episode narration with the
lecturer's cloned voice (zero-shot, llama-swap /v1/audio/speech).

Reads  episodes/<ep>/work/condensed/script.json
Writes episodes/<ep>/work/condensed/tts/para_<scene>_<i>.wav   (prepared clips)
       episodes/<ep>/work/condensed/narration_meta.json        (durations per scene/para)

Cache: each paragraph is synthesized once; cache key = md5(text+model).
"""
import base64, hashlib, json, os, sys, time, urllib.request, wave

V = "/media/timoti/Storage/Work/vidproj"
EP = os.environ.get("VIDPROJ_EPISODE", "01-etl")
E = f"{V}/episodes/{EP}"
C = f"{E}/work/condensed"
os.makedirs(f"{C}/tts", exist_ok=True)

sys.path.insert(0, f"{V}/scripts")
import redub_voice as RV

SWAP = "http://127.0.0.1:8080"
SR = 48000


def tts_synthesize_long(text, ref_b64, out_wav, model, timeout=900):
    body = {"model": model, "input": text, "speaker_ref_b64": ref_b64,
            "response_format": "wav", "seed": 1234}
    req = urllib.request.Request(SWAP + "/v1/audio/speech",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read()
    open(out_wav, "wb").write(raw)


def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    model = script.get("tts_model", "voxcpm2-tts-Sapphire")
    pace = script.get("pace", 1.0)

    # 1. reference voice from the source lecture (calm window, denoised)
    ref_wav, ref_text, ref_info = RV.extract_reference_voice(
        f"{E}/source/F6fCcoNNdEE.mp4", f"{E}/work/speech.json",
        f"{E}/work/rms.npy", f"{C}/voice_ref")
    ref_b64 = base64.b64encode(open(ref_wav, "rb").read()).decode()
    print(f"ref: {ref_info['source_start_sec']}s dur={ref_info['duration_sec']} wps={ref_info.get('words_per_sec')}")

    meta = {"model": model, "pace": pace, "scenes": []}
    for s in script["scenes"]:
        clips, offs, t = [], [], 0.0
        for i, para in enumerate(s["paras"]):
            key = hashlib.md5((para + model + str(pace)).encode()).hexdigest()[:12]
            clip = f"{C}/tts/{s['id']}_{i}_{key}.wav"
            if not os.path.exists(clip):
                raw = clip + ".raw.wav"
                t0 = time.time()
                tts_synthesize_long(para, ref_b64, raw, model)
                pcm, dur = RV.prepare_natural_clip(raw, pace=pace, breath_sec=0.28, sr=SR)
                with wave.open(clip, "wb") as w:
                    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
                    w.writeframes(pcm.tobytes())
                os.remove(raw)
                print(f"  [{s['id']} {i}] {len(para.split())}w -> {dur:.1f}s "
                      f"({time.time()-t0:.0f}s wall)")
            else:
                with wave.open(clip) as w:
                    dur = w.getnframes() / SR
            clips.append(clip); offs.append(round(t, 3)); t += dur
        # concatenate scene audio (clips are already frame-snapped, 48k stereo)
        scene_wav = f"{C}/tts/scene_{s['id']}.wav"
        with wave.open(scene_wav, "wb") as out:
            out.setnchannels(2); out.setsampwidth(2); out.setframerate(SR)
            for c in clips:
                with wave.open(c) as w:
                    out.writeframes(w.readframes(w.getnframes()))
        scene_dur = round(t, 3)
        meta["scenes"].append({"id": s["id"], "wav": scene_wav,
                               "duration": scene_dur,
                               "para_offsets": offs,
                               "n_paras": len(s["paras"])})
        print(f"scene {s['id']}: {scene_dur:.1f}s")

    meta["total"] = round(sum(x["duration"] for x in meta["scenes"]), 2)
    json.dump(meta, open(f"{C}/narration_meta.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"TOTAL narration: {meta['total']:.1f}s = {meta['total']/60:.1f} min")


if __name__ == "__main__":
    main()
