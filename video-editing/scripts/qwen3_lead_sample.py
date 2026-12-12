#!/usr/bin/env python3
"""Generate Qwen3-TTS sample for scene 'lead' only (15 sentences).
Output: tts/scene_lead_qwen3_aiden.wav (48kHz mono)
"""
import json, os, re, time, urllib.request, wave, subprocess
import numpy as np

MCP = "http://127.0.0.1:8797/mcp"
C = "/media/timoti/Storage/Work/vidproj/episodes/01-etl/work/condensed"
ENGINE = "qwen3-tts"
VOICE = "aiden"
RATE = "1.15"
SENT_GAP = 0.5
PARA_GAP = 0.5
SR_TARGET = 48000
_ws = "/home/timoti/.local/share/speech-studio/workspace"

def mcp_call(tool, args, rid=1):
    body = {"jsonrpc": "2.0", "id": rid, "method": "tools/call",
            "params": {"name": tool, "arguments": args}}
    req = urllib.request.Request(MCP, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=600) as r:
        resp = json.loads(r.read().decode())
    result = resp["result"]
    if result.get("isError"):
        raise RuntimeError(result["content"][0]["text"][:300])
    return result["content"][0]["text"]

def wait_job(job_id, timeout=600):
    """Poll job_get until done/error."""
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(5)
        st = json.loads(mcp_call("job_get", {"job_id": job_id}))
        status = st.get("status")
        if status in ("done", "error", "cancelled"):
            return st
    raise TimeoutError(f"job {job_id} not finished in {timeout}s")

def find_audio(pid):
    """Find the audio file in the project's takes/ or exports/ dir."""
    proj_dir = f"{_ws}/{pid}"
    for sub in ("takes", "exports"):
        d = os.path.join(proj_dir, sub)
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.endswith((".wav", ".flac", ".ogg")):
                    return os.path.join(d, f)
    raise FileNotFoundError(f"no audio in {proj_dir}")

def audio_to_pcm(path):
    """Convert any audio file to int16 mono @48kHz via ffmpeg."""
    cmd = ["ffmpeg", "-v", "error", "-i", path,
           "-ar", str(SR_TARGET), "-ac", "1", "-f", "s16le", "-"]
    out = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.int16)

def synth(text):
    """Synthesize one sentence via Qwen3-TTS. Returns pcm_int16@48k."""
    prefix = f"[rate:{RATE}] "
    full = prefix + text
    args = {"engine": ENGINE, "voice": VOICE, "lang": "ru", "text": full, "format": "wav"}
    t0 = time.time()
    res = json.loads(mcp_call("speak_text", args, rid=int(time.time())))

    if res.get("done"):
        # synchronous result
        path = res["file"]
    else:
        # async job
        job_id = res["job"]["id"]
        pid = res["project_id"]
        print(f"    job {job_id} submitted, waiting...", flush=True)
        st = wait_job(job_id)
        if st.get("status") == "error":
            raise RuntimeError(f"synth error: {st.get('error')}")
        path = find_audio(pid)

    pcm = audio_to_pcm(path)
    dur = len(pcm) / SR_TARGET
    print(f"  [{time.time()-t0:.0f}s wall] {dur:.1f}s audio: {text[:60]}...", flush=True)
    return pcm, dur

def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    lead = script["scenes"][0]
    assert lead["id"] == "lead"

    chunks = []
    total_t = 0.0
    for i, para in enumerate(lead["paras"]):
        sents = re.split(r"(?<=[.!?…])\s+", para.strip())
        sents = [s for s in sents if s]
        for si, sent in enumerate(sents):
            pcm, dur = synth(sent)
            chunks.append(pcm)
            total_t += dur
            if si < len(sents) - 1:
                gap = np.zeros(int(SENT_GAP * SR_TARGET), dtype=np.int16)
                chunks.append(gap)
                total_t += SENT_GAP
        gap = np.zeros(int(PARA_GAP * SR_TARGET), dtype=np.int16)
        chunks.append(gap)
        total_t += PARA_GAP

    full_pcm = np.concatenate(chunks)
    out_path = f"{C}/tts/scene_lead_qwen3_aiden.wav"
    with wave.open(out_path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_TARGET)
        w.writeframes(full_pcm.tobytes())
    print(f"\nDONE: {out_path}")
    print(f"Total duration: {len(full_pcm)/SR_TARGET:.1f}s")

if __name__ == "__main__":
    main()
