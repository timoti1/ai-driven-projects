#!/usr/bin/env python3
"""Condensed-episode TTS via Speech Studio (Supertonic 3 / Qwen3-TTS).

Per-sentence synthesis through the Speech Studio MCP HTTP API, with explicit
pauses:
  - SENT_GAP between sentences inside a paragraph (0.5 s)
  - PARA_GAP between paragraphs (0.5 s)
"[rate:R]" is prepended to the text to set speaking speed (read by every engine).

Config via env:
  SS_ENGINE    supertonic | qwen3-tts      (default supertonic)
  SS_VOICE     M3 | aiden | ...            (default M3)
  SS_RATE      e.g. 1.15 (empty = engine default)
  CONDENSED_DIR  dir holding script.json; writes narration_meta.json + tts/
  SS_SENTENCES  limit total sentences (for samples), default = all

Writes 48 kHz stereo scene WAVs + narration_meta.json (same schema as Silero).
"""
import json, os, re, time, wave, hashlib, urllib.request
import numpy as np

V = os.environ.get("VIDPROJ_ROOT", "/media/timoti/Storage/Work/vidproj")
EP = os.environ.get("VIDPROJ_EPISODE", "01-etl")
C = os.environ.get("CONDENSED_DIR", f"{V}/episodes/{EP}/work/condensed")
SR_TARGET = 48000
SENT_GAP = 0.5
PARA_GAP = 0.5

ENGINE = os.environ.get("SS_ENGINE", "supertonic")
VOICE  = os.environ.get("SS_VOICE", "M3")
RATE   = os.environ.get("SS_RATE", "1.15")
LIMIT  = int(os.environ.get("SS_SENTENCES", "0")) or None

MCP = "http://127.0.0.1:8797/mcp"
_ws = "/home/timoti/.local/share/speech-studio/workspace"
APP_DIR = "/media/timoti/Storage/Work/vidproj/work/speech-studio"
APP_BIN = f"{APP_DIR}/Speech-Studio-0.5.1-linux-x86_64-experimental.AppImage"


def restart_app():
    """Kill and relaunch the Speech Studio app (engine does not auto-recover)."""
    import subprocess, signal
    print("  restarting Speech Studio app...", flush=True)
    # find the AppImage PID (match the binary, not this shell)
    out = subprocess.run(["pgrep", "-f", "Speech-Studio-0.5.1-linux"],
                         capture_output=True, text=True).stdout.split()
    for pid in out:
        try:
            os.kill(int(pid), signal.SIGTERM)
        except Exception:
            pass
    time.sleep(4)
    subprocess.Popen([APP_BIN], cwd=APP_DIR,
                     stdout=open("/tmp/speechstudio_auto.log", "a"),
                     stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(30):
        time.sleep(3)
        if _port_up(8797):
            print("  app back up", flush=True)
            return
    raise RuntimeError("app did not come back up")


def _port_up(port):
    import socket
    s = socket.socket()
    try:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", port)) == 0
    finally:
        s.close()


def mcp_call(tool, args, rid=1):
    body = {"jsonrpc": "2.0", "id": rid, "method": "tools/call",
            "params": {"name": tool, "arguments": args}}
    req = urllib.request.Request(
        MCP, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=600) as r:
        resp = json.loads(r.read().decode())
    result = resp["result"]
    if result.get("isError"):
        raise RuntimeError(result["content"][0]["text"][:200])
    return result["content"][0]["text"]


def synth_sentence(text, cache_dir, max_retries=4):
    """Return (pcm_int16 @48k, duration_s). Cached by text+voice+engine hash.
    Retries on transient engine errors (stream errors, empty responses)."""
    prefix = f"[rate:{RATE}] " if RATE else ""
    full = prefix + text
    key = hashlib.md5((full + VOICE + ENGINE).encode()).hexdigest()[:12]
    cache = f"{cache_dir}/sent_{key}.wav"
    if os.path.exists(cache):
        pcm, sr = _read_wav(cache)
        out = _resample(pcm, sr)
        return out, len(out) / SR_TARGET

    args = {"engine": ENGINE, "voice": VOICE, "lang": "ru",
            "text": full, "format": "wav"}
    last_err = None
    for attempt in range(max_retries):
        try:
            res = json.loads(mcp_call("speak_text", args, rid=int(time.time())))
            if not res.get("done"):
                job_id = res["job"]["id"]
                pid = res["project_id"]
                while True:
                    time.sleep(3)
                    st = json.loads(mcp_call("job_get", {"job_id": job_id}))
                    if st.get("status") in ("done", "error"):
                        break
                if st.get("status") == "error":
                    raise RuntimeError(f"synth error: {st.get('error')}")
                exp = f"{_ws}/{pid}/exports"
                wavs = [f for f in os.listdir(exp) if f.endswith(".wav")]
                if not wavs:
                    raise RuntimeError(f"no wav in {exp}")
                path = os.path.join(exp, wavs[0])
            else:
                path = res["file"]
            pcm, sr = _read_wav(path)
            pcm48 = _resample(pcm, sr)
            with wave.open(cache, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR_TARGET)
                w.writeframes(pcm48.tobytes())
            return pcm48, len(pcm48) / SR_TARGET
        except Exception as e:
            last_err = e
            print(f"  error (attempt {attempt+1}/{max_retries}): {str(e)[:80]}", flush=True)
            # engine does not auto-recover -> restart the app, then retry
            try:
                restart_app()
            except Exception as re_err:
                print(f"  app restart failed: {re_err}", flush=True)
            time.sleep(3)
    raise RuntimeError(f"synth failed after {max_retries} retries: {last_err}")


def _read_wav(path):
    with wave.open(path) as w:
        sr = w.getframerate()
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return pcm, sr


def _resample(pcm, sr, target=SR_TARGET):
    if sr == target:
        return pcm
    n_old = len(pcm)
    n_new = int(n_old * target / sr)
    old_idx = np.linspace(0, n_old - 1, n_new)
    lo = np.floor(old_idx).astype(int)
    hi = np.minimum(lo + 1, n_old - 1)
    frac = (old_idx - lo).astype(np.float32)
    out = (pcm[lo].astype(np.float32) * (1 - frac) + pcm[hi].astype(np.float32) * frac)
    return (np.clip(out, -32768, 32767)).astype(np.int16)


def split_sentences(text):
    parts = re.split(r"(?<=[.!?…])\s+", text.strip())
    return [p for p in parts if p]


def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    cache_dir = f"{C}/tts"
    os.makedirs(cache_dir, exist_ok=True)

    meta = {"engine": f"speech-studio:{ENGINE}", "speaker": VOICE,
            "rate": RATE, "scenes": []}
    total_t = 0.0
    done_sents = 0
    stop = False
    for s in script["scenes"]:
        if stop:
            break
        chunks, offs, t = [], [], 0.0
        for i, para in enumerate(s["paras"]):
            offs.append(round(t, 3))
            sents = split_sentences(para)
            for si, sent in enumerate(sents):
                if LIMIT is not None and done_sents >= LIMIT:
                    stop = True
                    break
                pcm, dur = synth_sentence(sent, cache_dir)
                chunks.append(pcm)
                t += dur
                done_sents += 1
                if si < len(sents) - 1:
                    gap = np.zeros(int(SENT_GAP * SR_TARGET), dtype=np.int16)
                    chunks.append(gap)
                    t += SENT_GAP
            gap = np.zeros(int(PARA_GAP * SR_TARGET), dtype=np.int16)
            chunks.append(gap)
            t += PARA_GAP
            if stop:
                break
        if stop and t <= PARA_GAP:
            # scene had no real speech (limit hit before it) - skip
            continue
        scene_wav = f"{cache_dir}/scene_{s['id']}.wav"
        with wave.open(scene_wav, "wb") as out:
            out.setnchannels(2); out.setsampwidth(2); out.setframerate(SR_TARGET)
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
    print(f"TOTAL narration: {total_t:.1f}s = {total_t/60:.1f} min "
          f"({done_sents} sentences)")


if __name__ == "__main__":
    main()
