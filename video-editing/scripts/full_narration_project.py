#!/usr/bin/env python3
"""Full narration in ONE voice (fixed seed project). Usage: SEED=42 VOICE_TAG=female python3 ...
Blocks = sentences of all scenes; one project => one voice throughout.
Assembles scene wavs with small gaps + writes per-scene narration meta.
"""
import json, os, re, time, urllib.request, subprocess, wave
import numpy as np

MCP = "http://127.0.0.1:8797/mcp"
C = "/media/timoti/Storage/Work/vidproj/episodes/01-etl/work/condensed"
SEED = int(os.environ["SEED"])
TAG = os.environ["VOICE_TAG"]          # e.g. female / male
GAP_MS = 150                           # gap between sentence blocks
SR = 48000
WS = "/home/timoti/.local/share/speech-studio/workspace"

def jloads(s):
    return json.loads(s, strict=False)

def mcp_call(tool, args, rid=1):
    body = {"jsonrpc": "2.0", "id": rid, "method": "tools/call",
            "params": {"name": tool, "arguments": args}}
    req = urllib.request.Request(MCP, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=900) as r:
        resp = jloads(r.read().decode())
    res = resp["result"]
    if res.get("isError"):
        raise RuntimeError(res["content"][0]["text"][:300])
    return res["content"][0]["text"]


def jloads_unused():
    pass

def wait_job(j, timeout=1800):
    t0 = time.time()
    while time.time() - t0 < timeout:
        time.sleep(8)
        st = jloads(mcp_call("job_get", {"job_id": j}))
        if st.get("status") in ("done", "error"):
            return st
    raise TimeoutError(j)

def read_wav(path):
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.int16)

def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    # blocks: sentences in order; keep mapping scene -> [(para_idx, sent_idx)]
    all_sents = []   # (scene_id, para_idx, text)
    for s in script["scenes"]:
        for pi, para in enumerate(s["paras"]):
            for sent in [x for x in re.split(r"(?<=[.!?…])\s+", para.strip()) if x]:
                all_sents.append((s["id"], pi, sent))
    text = "\n".join(t for _, _, t in all_sents)
    print(f"creating project with {len(all_sents)} blocks...", flush=True)

    txt = mcp_call("project_create",
        {"name": f"narration_{TAG}_seed{SEED}", "text": text, "lang": "ru", "engine": "higgs"},
        rid=int(time.time()))
    pid = re.search(r'"project_id":\s*"([a-f0-9]+)"', txt).group(1)
    print("pid:", pid, flush=True)
    with open(f"{C}/tts/full_{TAG}_pid.txt", "w") as f:
        f.write(pid)

    # fix the seed
    proj_txt = mcp_call("project_get", {"pid": pid})
    # response may be truncated; extract just the params block we need to patch via regex-free approach:
    # fetch, if truncated fall back to constructing minimal update
    try:
        proj = json.loads(proj_txt, strict=False)
        p = proj.get("project", proj)
        p["settings"]["params"]["seed_mode"] = "fixed"
        p["settings"]["params"]["seed"] = SEED
        mcp_call("project_update", {"pid": pid, "project": p})
    except json.JSONDecodeError:
        print("project_get truncated; setting seed via projects API not possible, using default random seed", flush=True)

    st = wait_job(jloads(mcp_call("project_synth", {"pid": pid}, rid=int(time.time())))["job_id"])
    print("synth status:", st.get("status"), flush=True)
    if st.get("status") == "error":
        chk = jloads(mcp_call("project_export_check", {"pid": pid}))
        for b in [x["block"] for x in chk.get("problems", [])]:
            print("  re-voicing failed block", b, flush=True)
            wait_job(jloads(mcp_call("project_synth",
                {"pid": pid, "ids": [b], "force": True}, rid=int(time.time())))["job_id"])
        chk2 = jloads(mcp_call("project_export_check", {"pid": pid}))
        if chk2.get("problems"):
            raise RuntimeError(f"still failing: {chk2['problems']}")

    st = wait_job(jloads(mcp_call("project_export",
        {"pid": pid, "format": "wav", "per_block": True}, rid=int(time.time())))["job_id"])
    if st.get("status") == "error":
        raise RuntimeError(f"export error: {st.get('error')}")

    # block order == sentence order; map to scenes
    exp = f"{WS}/{pid}/exports"
    # per_block export names blocks; use project_get blocks order
    proj = jloads(mcp_call("project_get", {"pid": pid}))
    p = proj.get("project", proj)
    # find block files: takes? Use per_block exports folder listing sorted?
    # Instead: use project_timeline after synth for per-block durations? Safer:
    # per_block exports have predictable names; match count.
    block_wavs = sorted([f for f in os.listdir(exp) if f.endswith(".wav")])
    print("block wavs:", len(block_wavs), "expected:", len(all_sents), flush=True)
    if len(block_wavs) != len(all_sents):
        # fallback: assemble from the single full export using timeline
        raise RuntimeError(f"per_block count mismatch: {len(block_wavs)}")

    # assemble scenes
    outdir = f"{C}/tts/full_{TAG}"
    os.makedirs(outdir, exist_ok=True)
    idx = 0
    meta = {"engine": f"speech-studio:higgs", "seed": SEED, "tag": TAG, "scenes": []}
    total = 0.0
    gap = np.zeros(int(GAP_MS / 1000 * SR), dtype=np.int16)
    for s in script["scenes"]:
        chunks = []
        para_offsets = []
        cur_t = 0.0
        prev_para = None
        for pi, para in enumerate(s["paras"]):
            para_offsets.append(round(cur_t, 3))
            n = len([x for x in re.split(r"(?<=[.!?…])\s+", para.strip()) if x])
            for si in range(n):
                path = os.path.join(exp, block_wavs[idx]); idx += 1
                pcm = read_wav(path)
                chunks.append(pcm)
                cur_t += len(pcm) / SR
                if si < n - 1:
                    chunks.append(gap); cur_t += GAP_MS / 1000
            chunks.append(gap); cur_t += GAP_MS / 1000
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
        meta["scenes"].append({"id": s["id"], "duration": fd, "para_offsets": para_offsets})
        total += fd
        print(f"scene {s['id']}: {fd:.1f}s", flush=True)
    meta["total"] = total
    with open(f"{outdir}/narration_meta.json", "w") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)
    print(f"TOTAL {TAG}: {total:.1f}s = {total/60:.1f} min")

if __name__ == "__main__":
    main()
