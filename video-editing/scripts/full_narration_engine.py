#!/usr/bin/env python3
"""Full narration with one engine voice for all scenes. ENGINE=higgs|audio8.
Applies atempo 1.2 post-processing. Writes scene_<id>_<engine>.wav + meta."""
import json, os, re, time, urllib.request, wave, subprocess, hashlib
import numpy as np

MCP = "http://127.0.0.1:8797/mcp"
C = os.environ.get("CONDENSED_DIR", "/media/timoti/Storage/Work/vidproj/episodes/01-etl/work/condensed")
ENGINE = os.environ.get("ENGINE", "higgs")
TEMPO = "1.2"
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
        resp = json.loads(r.read().decode())
    res = resp["result"]
    if res.get("isError"):
        raise RuntimeError(res["content"][0]["text"][:300])
    return res["content"][0]["text"]

def wait_job(job_id, timeout=1200):
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(5)
        st = json.loads(mcp_call("job_get", {"job_id": job_id}))
        if st.get("status") in ("done", "error", "cancelled"):
            return st
    raise TimeoutError(f"job {job_id} timeout")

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
    key = hashlib.md5((ENGINE + "|" + text).encode()).hexdigest()[:12]
    cache = f"{cache_dir}/sent_{ENGINE}_{key}.wav"
    if os.path.exists(cache):
        with wave.open(cache) as w:
            return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    args = {"engine": ENGINE, "lang": "ru", "text": text, "format": "wav", "seconds": 55}
    for attempt in range(4):
        try:
            t0 = time.time()
            res = json.loads(mcp_call("speak_text", args, rid=int(time.time())))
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

def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    cache_dir = f"{C}/tts"
    os.makedirs(cache_dir, exist_ok=True)
    out_dir = f"{cache_dir}/full_{ENGINE}"
    os.makedirs(out_dir, exist_ok=True)
    meta = {"engine": f"speech-studio:{ENGINE}", "tempo": TEMPO, "scenes": []}
    total = 0.0
    for s in script["scenes"]:
        chunks = []; t = 0.0
        for para in s["paras"]:
            sents = [x for x in re.split(r"(?<=[.!?…])\s+", para.strip()) if x]
            for si, sent in enumerate(sents):
                pcm = synth(sent, cache_dir)
                chunks.append(pcm); t += len(pcm) / SR
                if si < len(sents) - 1:
                    chunks.append(np.zeros(int(SENT_GAP*SR), dtype=np.int16)); t += SENT_GAP
            chunks.append(np.zeros(int(PARA_GAP*SR), dtype=np.int16)); t += PARA_GAP
        raw = np.concatenate(chunks)
        raw_path = f"{out_dir}/{s['id']}_raw.wav"
        with wave.open(raw_path, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(raw.tobytes())
        # atempo
        final = f"{out_dir}/scene_{s['id']}.wav"
        subprocess.run(["ffmpeg", "-y", "-i", raw_path, "-filter:a", f"atempo={TEMPO}",
                        "-ar", str(SR), "-ac", "1", final], check=True, capture_output=True)
        fd = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                             "-of", "csv=p=0", final], capture_output=True, text=True).stdout.strip()
        fd = float(fd)
        os.remove(raw_path)
        meta["scenes"].append({"id": s["id"], "duration": fd})
        total += fd
        print(f"scene {s['id']}: {fd:.1f}s", flush=True)
    meta["total"] = total
    with open(f"{out_dir}/narration_meta.json", "w") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)
    print(f"TOTAL {ENGINE}: {total:.1f}s = {total/60:.1f} min")

if __name__ == "__main__":
    main()
