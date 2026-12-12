#!/usr/bin/env python3
"""Full narration with fixed-seed Higgs voice (one voice throughout).
Usage: SEED=20 TAG=male python3 scripts/full_narration_seeded.py
Per-sentence synthesis, 0.5s gaps, atempo 1.2, scene wavs + meta."""
import json, os, re, time, urllib.request, wave, subprocess, hashlib
import numpy as np

MCP = "http://127.0.0.1:8797/mcp"
C = "/media/timoti/Storage/Work/vidproj/episodes/01-etl/work/condensed"
SEED = int(os.environ["SEED"])
TAG = os.environ["TAG"]
SENT_GAP = 0.5
PARA_GAP = 0.5
SR = 48000

def mcp_call(tool, args, rid=1):
    body = {"jsonrpc": "2.0", "id": rid, "method": "tools/call",
            "params": {"name": tool, "arguments": args}}
    req = urllib.request.Request(MCP, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=900) as r:
        resp = json.loads(r.read().decode(), strict=False)
    res = resp["result"]
    if res.get("isError"):
        raise RuntimeError(res["content"][0]["text"][:300])
    return res["content"][0]["text"]

def wait_job(j, timeout=1200):
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(5)
        st = json.loads(mcp_call("job_get", {"job_id": j}), strict=False)
        if st.get("status") in ("done", "error"):
            return st
    raise TimeoutError(j)

def find_audio(pid):
    proj = f"/home/timoti/.local/share/speech-studio/workspace/{pid}"
    for sub in ("takes", "exports"):
        d = os.path.join(proj, sub)
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                if f.endswith((".wav", ".flac", ".ogg")):
                    return os.path.join(d, f)
    raise FileNotFoundError(f"no audio in {proj}")

def audio_to_pcm(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.int16)

def synth(text, cache_dir):
    key = hashlib.md5(f"higgs|{SEED}|{text}".encode()).hexdigest()[:12]
    cache = f"{cache_dir}/sent_h{SEED}_{key}.wav"
    if os.path.exists(cache):
        with wave.open(cache) as w:
            return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    args = {"engine": "higgs", "lang": "ru", "text": text, "format": "wav",
            "seed": SEED, "seconds": 55}
    temps = [None, 0.6, 1.0, 0.7, 0.9]
    for attempt in range(5):
        try:
            t0 = time.time()
            args2 = dict(args)
            if temps[attempt] is not None:
                args2["temperature"] = temps[attempt]
            res = json.loads(mcp_call("speak_text", args2, rid=int(time.time())), strict=False)
            if not res.get("done"):
                st = wait_job(res["job"]["id"])
                if st.get("status") == "error":
                    raise RuntimeError(str(st.get("error")))
                path = find_audio(res["project_id"])
            else:
                path = res["file"]
            pcm = audio_to_pcm(path)
            with wave.open(cache, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
                w.writeframes(pcm.tobytes())
            print(f"  [{time.time()-t0:.0f}s] {len(pcm)/SR:.1f}s {text[:55]}", flush=True)
            return pcm
        except Exception as e:
            print(f"  retry {attempt+1}: {str(e)[:90]}", flush=True)
            time.sleep(5)
    raise RuntimeError(f"failed: {text[:60]}")

def split_sents(text):
    return [s for s in re.split(r"(?<=[.!?…])\s+", text.strip()) if s]

def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    cache_dir = f"{C}/tts"
    outdir = f"{cache_dir}/full_{TAG}"
    os.makedirs(outdir, exist_ok=True)
    meta = {"engine": "speech-studio:higgs", "seed": SEED, "tag": TAG, "scenes": []}
    total = 0.0
    gap_s = np.zeros(int(SENT_GAP * SR), dtype=np.int16)
    for s in script["scenes"]:
        chunks = []; para_offsets = []; t = 0.0
        for pi, para in enumerate(s["paras"]):
            para_offsets.append(round(t, 3))
            sents = split_sents(para)
            for si, sent in enumerate(sents):
                pcm = synth(sent, cache_dir)
                chunks.append(pcm); t += len(pcm) / SR
                if si < len(sents) - 1:
                    chunks.append(gap_s); t += SENT_GAP
            chunks.append(gap_s); t += PARA_GAP
        raw = np.concatenate(chunks)
        rawp = f"{outdir}/{s['id']}_raw.wav"
        with wave.open(rawp, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(raw.tobytes())
        final = f"{outdir}/scene_{s['id']}.wav"
        subprocess.run(["ffmpeg", "-y", "-i", rawp, "-af", "atempo=1.2",
                        "-ar", str(SR), "-ac", "1", final], check=True, capture_output=True)
        fd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
            "format=duration", "-of", "csv=p=0", final], capture_output=True, text=True).stdout)
        os.remove(rawp)
        meta["scenes"].append({"id": s["id"], "wav": final, "duration": fd,
                               "para_offsets": para_offsets, "n_paras": len(s["paras"])})
        total += fd
        print(f"scene {s['id']}: {fd:.1f}s", flush=True)
    meta["total"] = total
    with open(f"{outdir}/narration_meta.json", "w") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)
    print(f"TOTAL {TAG}: {total:.1f}s = {total/60:.1f} min")

if __name__ == "__main__":
    main()
