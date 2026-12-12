#!/usr/bin/env python3
"""Generate samples for scene 'lead' with a given engine. Usage: ENGINE=audio8 python3 ..."""
import json, os, re, time, urllib.request, wave, subprocess
import numpy as np

MCP = "http://127.0.0.1:8797/mcp"
C = "/media/timoti/Storage/Work/vidproj/episodes/01-etl/work/condensed"
ENGINE = os.environ.get("ENGINE", "higgs")
SENT_GAP = 0.5
PARA_GAP = 0.5
SR_TARGET = 48000

def mcp_call(tool, args, rid=1):
    body = {"jsonrpc": "2.0", "id": rid, "method": "tools/call",
            "params": {"name": tool, "arguments": args}}
    req = urllib.request.Request(MCP, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=900) as r:
        resp = json.loads(r.read().decode())
    result = resp["result"]
    if result.get("isError"):
        raise RuntimeError(result["content"][0]["text"][:300])
    return result["content"][0]["text"]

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
    cmd = ["ffmpeg", "-v", "error", "-i", path,
           "-ar", str(SR_TARGET), "-ac", "1", "-f", "s16le", "-"]
    out = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.int16)

def synth(text):
    args = {"engine": ENGINE, "lang": "ru", "text": text,
            "format": "wav", "seconds": 55}
    t0 = time.time()
    res = json.loads(mcp_call("speak_text", args, rid=int(time.time())))
    if not res.get("done"):
        job_id = res["job"]["id"]; pid = res["project_id"]
        st = wait_job(job_id)
        if st.get("status") == "error":
            raise RuntimeError(f"synth error: {st.get('error')}")
        path = find_audio(pid)
    else:
        path = res["file"]
    pcm = audio_to_pcm(path)
    dur = len(pcm) / SR_TARGET
    print(f"  [{time.time()-t0:.0f}s wall] {dur:.1f}s audio: {text[:60]}", flush=True)
    return pcm, dur

def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    lead = script["scenes"][0]
    chunks = []; total_t = 0.0
    for para in lead["paras"]:
        sents = [s for s in re.split(r"(?<=[.!?…])\s+", para.strip()) if s]
        for si, sent in enumerate(sents):
            pcm, dur = synth(sent)
            chunks.append(pcm); total_t += dur
            if si < len(sents) - 1:
                chunks.append(np.zeros(int(SENT_GAP*SR_TARGET), dtype=np.int16))
                total_t += SENT_GAP
        chunks.append(np.zeros(int(PARA_GAP*SR_TARGET), dtype=np.int16))
        total_t += PARA_GAP
    full = np.concatenate(chunks)
    out = f"{C}/tts/scene_lead_{ENGINE}.wav"
    with wave.open(out, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_TARGET)
        w.writeframes(full.tobytes())
    print(f"\nDONE {ENGINE}: {out}  total {len(full)/SR_TARGET:.1f}s")

if __name__ == "__main__":
    main()
