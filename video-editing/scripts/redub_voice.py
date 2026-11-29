#!/usr/bin/env python3
"""
redub_voice.py -- transcribe, clean/paraphrase with LLM, re-synthesize with
zero-shot voice cloning via llama-swap at NATURAL speaking pace (speed=1.0),
and time-warp the video stream per utterance so the voice flows with tight
natural pauses (0.20 s) while staying 100% synchronized with every screen
action and dashboard topic row.

Why video-follows-audio (and NOT audio-padded-to-video):
  When filler words ("вот", "ну", "то есть", "как бы", stumbles, repetitions)
  are removed by the LLM, the cleaned sentence is 20-35% shorter than the
  original rambling slot.  If you keep the video slot at its original length,
  you get either 3-6 seconds of dead silence between sentences or artificial
  atempo time-stretching that degrades voice quality.
  Instead:
    1. Every synthesized sentence is kept at its natural TTS pace (1.0x) with
       a tight, natural 0.20 s breath between sentences.
    2. For each utterance window [src_s, src_e] in content_src, the video
       slice is time-scaled via `setpts=(new_dur/old_dur)*(PTS-STARTPTS)` to
       match `new_dur` of the clean voice clip.  Because screen-recording frames
       are mostly static code/diagrams with cursor movement, a 1.1x-1.4x video
       tightening is visually seamless while the voice sounds completely human,
       unhurried, and free of awkward pauses.

Usage:
  VIDPROJ_EPISODE=02-formats .venv/bin/python scripts/redub_voice.py --duration 180
  VIDPROJ_EPISODE=02-formats .venv/bin/python scripts/redub_voice.py --tts-model fish-s2-pro-tts-Sapphire --duration 120
"""
import argparse
import base64
import json
import math
import os
import re
import subprocess
import sys
import time
import urllib.request
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project as PR                                              # noqa: E402
import render as R                                                # noqa: E402

SR = 48000


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, **kw)


def stt_transcribe(wav_path, stt_url="http://127.0.0.1:8002/v1/audio/transcriptions"):
    """Transcribe a WAV file via the local Parakeet-Ultra OpenAI-compatible server."""
    p = sh(["curl", "-s", "--max-time", "60", stt_url,
            "-F", f"file=@{wav_path}"], text=True)
    if p.returncode != 0 or not p.stdout.strip():
        raise RuntimeError(f"STT failed on {wav_path}: {p.stderr}")
    d = json.loads(p.stdout)
    return d.get("text", "").strip()


def llm_polish_batch(segments, llm_url="http://127.0.0.1:8080/v1/chat/completions",
                     llm_model="qwen3.8-27b-IQ3XXS-Uncensored-ROCm"):
    """
    Polish raw ASR segments using the local LLM on llama-swap.
    Removes filler words, stumbles, and repetitions while keeping a full,
    natural, unhurried lecturing style.
    """
    items = [{"id": i, "dur_sec": round(s["end"] - s["start"], 1), "raw": s["raw"]}
             for i, s in enumerate(segments)]
    sys_prompt = (
        "Ты — литературный и технический редактор русскоязычного курса по Data Engineering. "
        "Твоя задача — улучшить расшифровку живой речи лектора для последующей переозвучки его же голосом (TTS).\n"
        "Правила:\n"
        "1. Убери слова-паразиты («вот», «ну», «то есть», «как бы», «собственно», «значит», «так сказать»), "
        "повторы одних и тех же слов подряд, оговорки и незаконченные обрывки фраз.\n"
        "2. Сохрани живой, естественный, спокойный и обстоятельный тон автора-лектора (от первого лица / «мы»). "
        "Не делай фразы слишком короткими или рублеными: пусть мысль звучит полно и плавно.\n"
        "3. Технические термины и расширения пиши так, чтобы русский TTS прочитал их естественно и без ошибок: "
        "общепринятые аббревиатуры (CSV, JSON, XML, SQL, ETL, TXT, PDF, MP3, MP4) оставляй как есть, а сложные "
        "для чтения латинские слова пиши по-русски или с пояснением (например: «формат Паркет» вместо Parquet, "
        "«документы Ворд» вместо DOCX, «электронные книги» вместо EPUB).\n"
        "4. Верни ТОЛЬКО валидный JSON-массив объектов вида [{\"id\": 0, \"clean\": \"...\"}, ...] без обёрток и комментариев."
    )
    user_prompt = json.dumps(items, ensure_ascii=False, indent=2)
    payload = json.dumps({
        "model": llm_model,
        "messages": [
            {"role": "system", "content": sys_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": 0.3,
        "max_tokens": 8192,
        "chat_template_kwargs": {"enable_thinking": False}
    }).encode("utf-8")

    req = urllib.request.Request(
        llm_url, data=payload,
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    msg = data["choices"][0]["message"]
    content = (msg.get("content") or msg.get("reasoning_content") or "").strip()
    m = re.search(r"\[.*\]", content, flags=re.S)
    if not m:
        raise RuntimeError(f"LLM did not return a JSON array:\n{content}")
    cleaned = json.loads(m.group(0))
    by_id = {int(x["id"]): x["clean"].strip() for x in cleaned if "id" in x and "clean" in x}
    for i, s in enumerate(segments):
        s["clean"] = by_id.get(i, s["raw"])
    return segments


def tts_synthesize(text, ref_b64, ref_text, out_wav,
                   tts_url="http://127.0.0.1:8080/v1/audio/speech",
                   tts_model="voxcpm2-tts-Sapphire", seed=42):
    """Synthesize one utterance via llama-swap's /v1/audio/speech endpoint."""
    body = {
        "model": tts_model,
        "input": text,
        "speaker_ref_b64": ref_b64,
        "response_format": "wav",
        "seed": seed
    }
    if "s2-pro" in tts_model or "qwen3-tts" in tts_model:
        body["speaker_ref_text"] = ref_text
    if "qwen3-tts" in tts_model:
        body["lang"] = "ru"

    req = urllib.request.Request(
        tts_url,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        raw_wav = resp.read()
    with open(out_wav, "wb") as fh:
        fh.write(raw_wav)


def extract_reference_voice(src_mp4, speech_json, rms_npy, out_dir):
    """
    Pick a calm, well-paced 11-13 s clean speech window from the source recording
    (moderate speaking rate ~2.1-2.4 words/sec so the cloned voice is never rushed),
    extract and denoise it, and return (wav_path, transcript, info).
    """
    os.makedirs(out_dir, exist_ok=True)
    meta_path = os.path.join(out_dir, "ref_meta_calm.json")
    ref_wav = os.path.join(out_dir, "author_ref_calm.wav")
    if os.path.exists(meta_path) and os.path.exists(ref_wav):
        info = json.load(open(meta_path, encoding="utf-8"))
        return ref_wav, info["transcript"], info

    sp = json.load(open(speech_json, encoding="utf-8"))
    rms = np.load(rms_npy)
    words = sp["words"]

    best = None
    for i in range(0, len(words), 3):
        t0 = words[i]["t"]
        if t0 < 200 or t0 > max(1200, words[-1]["t"] - 120):
            continue
        j = i
        max_gap = 0.0
        while j + 1 < len(words) and words[j + 1]["t"] - t0 < 12.6:
            max_gap = max(max_gap, words[j + 1]["t"] - words[j]["t"])
            j += 1
        dur = words[j]["t"] + 0.4 - t0
        n_words = j - i + 1
        wps = n_words / max(dur, 1.0)
        # Prefer calm, steady delivery (1.9..2.35 words/sec) with high audio presence
        if 10.5 <= dur <= 13.5 and max_gap < 0.85 and 1.9 <= wps <= 2.35:
            a, b = int(t0 * 100), int((t0 + dur) * 100)
            seg = rms[a:b]
            speech_share = float((seg > -34.0).mean())
            mean_db = float(np.nanmean(seg))
            if speech_share >= 0.72:
                score = speech_share - 0.3 * abs(wps - 2.15) + 0.01 * mean_db
                if best is None or score > best[0]:
                    best = (score, speech_share, mean_db, round(t0, 2), round(dur, 2), round(wps, 2))

    if best is None:
        t0, dur, speech_share, mean_db, wps = 7502.3, 13.3, 0.76, -30.5, 2.15
    else:
        _, speech_share, mean_db, t0, dur, wps = best

    sh(["ffmpeg", "-y", "-v", "error", "-ss", str(t0), "-t", str(dur),
        "-i", src_mp4, "-vn",
        "-af", "highpass=f=70,afftdn=nr=11:nf=-32",
        "-ar", "24000", "-ac", "1", ref_wav], check=True)
    transcript = stt_transcribe(ref_wav)
    info = {
        "source_start_sec": t0,
        "duration_sec": dur,
        "words_per_sec": wps,
        "speech_density": round(speech_share, 3),
        "mean_rms_db": round(mean_db, 1),
        "transcript": transcript
    }
    json.dump(info, open(meta_path, "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    return ref_wav, transcript, info


def build_utterance_windows(audio_cut_wav, total_dur, target_win=11.0, min_win=6.0, max_win=14.5):
    """
    Partition [0, total_dur] of audio_cut.wav into utterance windows by snapping
    boundaries to the quietest 120 ms pocket near every target_win seconds.
    """
    p = sh(["ffmpeg", "-v", "error", "-t", str(total_dur), "-i", audio_cut_wav,
            "-ar", "16000", "-ac", "1", "-f", "f32le", "-"])
    y = np.frombuffer(p.stdout, dtype=np.float32)
    sr = 16000
    hop = int(0.02 * sr)
    n_frames = len(y) // hop
    env = np.sqrt(np.mean(y[:n_frames * hop].reshape(n_frames, hop) ** 2, axis=1) + 1e-12)

    windows = []
    cur = 0.0
    while cur + min_win < total_dur:
        if total_dur - cur <= max_win:
            windows.append((round(cur, 2), round(total_dur, 2)))
            cur = total_dur
            break
        lo = cur + min_win
        hi = min(cur + max_win, total_dur - 2.0)
        i_lo, i_hi = int(lo / 0.02), int(hi / 0.02)
        kernel = np.ones(6) / 6.0
        sm = np.convolve(env[i_lo:i_hi], kernel, mode="same")
        times = np.arange(i_lo, i_hi) * 0.02
        penalty = 0.15 * np.abs(times - (cur + target_win)) / target_win * np.median(sm)
        best_idx = i_lo + int(np.argmin(sm + penalty))
        nxt = round(best_idx * 0.02, 2)
        windows.append((round(cur, 2), nxt))
        cur = nxt
    if cur < total_dur:
        if windows:
            windows[-1] = (windows[-1][0], round(total_dur, 2))
        else:
            windows.append((0.0, round(total_dur, 2)))
    return windows


def prepare_natural_clip(in_wav, pace=0.96, breath_sec=0.22, sr=SR, fps=25,
                         min_total=None, max_pad=1.1):
    """
    Prepare a synthesized utterance at natural speaking pace (no slot padding!):
      - trims dead leading/trailing silence (> -44 dBFS)
      - compresses any internal pause > 0.32 s inside the TTS clip down to 0.18 s
      - optionally applies a subtle pace adjustment (default 0.96x = slightly
        calmer, more authoritative lecture cadence)
      - adds a tight `breath_sec` (0.22 s) inter-sentence breath snapped to an
        exact multiple of 1/fps (40 ms) so video+audio frame counts match to the sample.

    `min_total` is the shortest clip the caller will accept.  The video slice this
    clip replaces is time-warped to match it, and a warp faster than ~1.5x reads
    as fast-forward: rather than speeding the picture up further, the clip is
    gently padded up to `min_total`.  The caller caps the pad, so a long dead
    silence can never appear.
    Returns (pcm_int16_stereo, exact_clip_dur_sec).
    """
    if pace != 1.0:
        paced_wav = in_wav + ".paced.wav"
        sh(["ffmpeg", "-y", "-v", "error", "-i", in_wav,
            "-af", f"atempo={pace:.4f}", "-ar", str(sr), "-ac", "1", paced_wav], check=True)
        src_for_read = paced_wav
    else:
        src_for_read = in_wav

    p = sh(["ffmpeg", "-v", "error", "-i", src_for_read,
            "-ar", str(sr), "-ac", "1", "-f", "f32le", "-"])
    if src_for_read != in_wav and os.path.exists(src_for_read):
        os.remove(src_for_read)
    y = np.frombuffer(p.stdout, dtype=np.float32)
    if len(y) == 0:
        n_samp = int(round(0.4 * sr))
        return np.zeros((n_samp, 2), dtype="<i2"), 0.4

    # 1. Trim dead silence at edges
    win = int(0.02 * sr)
    active = np.where(np.abs(y) > 0.007)[0]
    if len(active) > 0:
        a = max(0, active[0] - win)
        b = min(len(y), active[-1] + win)
        y = y[a:b]

    # 2. Compact any internal silence pocket longer than 0.30 s down to 0.16 s
    blk = int(0.02 * sr)   # 20 ms blocks
    n_blk = len(y) // blk
    if n_blk > 10:
        rms_b = np.sqrt(np.mean(y[:n_blk * blk].reshape(n_blk, blk) ** 2, axis=1))
        silent = rms_b < 0.006
        keep_chunks = []
        run_start = 0
        in_sil = False
        for k in range(n_blk):
            if silent[k] and not in_sil:
                keep_chunks.append(y[run_start * blk:k * blk])
                run_start = k
                in_sil = True
            elif not silent[k] and in_sil:
                sil_blks = k - run_start
                kept_blks = min(sil_blks, 8)   # max 8 * 20ms = 160ms internal pause
                keep_chunks.append(y[run_start * blk:(run_start + kept_blks) * blk])
                run_start = k
                in_sil = False
        keep_chunks.append(y[run_start * blk:])
        y = np.concatenate(keep_chunks)

    # 3. Peak-normalize to -3 dBFS (0.68)
    pk = float(np.max(np.abs(y))) if len(y) else 0.0
    if pk > 0.01:
        y = y * (0.68 / pk)

    # 4. 15 ms cosine fade at both ends
    fade_n = min(int(0.015 * sr), len(y) // 4)
    if fade_n > 0:
        ramp = 0.5 * (1.0 - np.cos(np.linspace(0, math.pi, fade_n, dtype=np.float32)))
        y[:fade_n] *= ramp
        y[-fade_n:] *= ramp[::-1]

    # 5. Snap total duration (speech + breath_sec) to an exact video frame boundary (1/fps = 40ms)
    raw_total = len(y) / sr + breath_sec
    if min_total and raw_total < min_total:
        raw_total = min(min_total, raw_total + max_pad)
    n_video_frames = max(1, int(round(raw_total * fps)))
    exact_dur = round(n_video_frames / fps, 4)
    target_n = int(round(exact_dur * sr))

    out = np.zeros(target_n, dtype=np.float32)
    lead = min(int(0.06 * sr), max(0, (target_n - len(y)) // 3))
    copy_n = min(len(y), target_n - lead)
    out[lead:lead + copy_n] = y[:copy_n]

    pcm_mono = np.clip(out * 32767.0, -32768, 32767).astype("<i2")
    return np.column_stack([pcm_mono, pcm_mono]), exact_dur


def measure_voice_metrics(wav_path, ref_wav_path, sr=24000):
    """Return (f0_median_hz, pitch_spread_semitones, spectral_cosine_vs_ref)."""
    def load_f32(path):
        p = sh(["ffmpeg", "-v", "error", "-i", path,
                "-ar", str(sr), "-ac", "1", "-f", "f32le", "-"])
        return np.frombuffer(p.stdout, dtype=np.float32)

    def f0_stats(y):
        win, hop = int(0.04 * sr), int(0.015 * sr)
        f0s = []
        for i in range(0, len(y) - win, hop):
            f = y[i:i + win]
            if np.sqrt(np.mean(f ** 2)) < 0.015:
                continue
            f = f - f.mean()
            corr = np.correlate(f, f, mode="full")[win - 1:]
            corr /= (corr[0] + 1e-8)
            lo, hi = int(sr / 260), int(sr / 70)
            seg = corr[lo:hi]
            if len(seg) and seg.max() > 0.45:
                f0s.append(sr / (lo + int(np.argmax(seg))))
        if not f0s:
            return 0.0, 0.0
        f0s = np.array(f0s)
        st = 12.0 * np.log2(np.percentile(f0s, 85) / max(np.percentile(f0s, 15), 1.0))
        return round(float(np.median(f0s)), 1), round(float(st), 2)

    def spec_vec(y):
        win, hop = int(0.032 * sr), int(0.016 * sr)
        w = np.hanning(win)
        specs = [np.abs(np.fft.rfft(y[i:i + win] * w))
                 for i in range(0, len(y) - win, hop)
                 if np.sqrt(np.mean(y[i:i + win] ** 2)) >= 0.015]
        if not specs:
            return np.zeros(16)
        S = np.mean(specs, axis=0)
        freqs = np.fft.rfftfreq(win, 1.0 / sr)
        edges = np.geomspace(80, 8000, 17)
        v = np.array([np.log10(np.mean(S[(freqs >= a) & (freqs < b)] ** 2) + 1e-10)
                      for a, b in zip(edges[:-1], edges[1:])])
        v -= v.mean()
        return v / (np.linalg.norm(v) + 1e-8)

    y = load_f32(wav_path)
    y_ref = load_f32(ref_wav_path)
    f0, st = f0_stats(y)
    ref_f0, ref_st = f0_stats(y_ref)
    cos = round(float(np.dot(spec_vec(y), spec_vec(y_ref))), 3)
    return {
        "cloned_f0_hz": f0,
        "cloned_pitch_spread_st": st,
        "reference_f0_hz": ref_f0,
        "reference_pitch_spread_st": ref_st,
        "spectral_cosine_similarity": cos
    }


def warp_video_to_segments(content_src, segments, redub_wav, out_body_mp4):
    """
    Time-warp each utterance window [start, end] of content_src so its duration
    equals segment['tts_dur'] (the natural, unpadded voice duration), then concat
    and mux with redub_wav.  Every visual demonstration and dashboard highlight
    stays locked to the exact sentence describing it, with zero dead pauses.
    """
    vparts = []
    outs = []
    for i, s in enumerate(segments):
        s0, e0 = s["start"], s["end"]
        old_d = max(e0 - s0, 0.04)
        new_d = s["tts_dur"]
        ratio = new_d / old_d
        vparts.append(
            f"[0:v]trim=start={s0:.3f}:end={e0:.3f},"
            f"setpts={ratio:.6f}*(PTS-STARTPTS),"
            f"fps=25,format=yuv420p[v{i}]"
        )
        outs.append(f"[v{i}]")
    new_total = round(sum(s["tts_dur"] for s in segments), 3)
    vparts.append(
        "".join(outs) + f"concat=n={len(segments)}:v=1:a=0,"
        f"fade=t=in:st=0:d=0.4,fade=t=out:st={max(new_total - 1.0, 0):.3f}:d=1.0,"
        f"format=nv12,hwupload[vout]"
    )
    vparts.append(
        f"[1:a]afade=t=in:st=0:d=0.4,"
        f"afade=t=out:st={max(new_total - 1.0, 0):.3f}:d=1.0[aout]"
    )
    fscript = PR.render("filter_redub.txt")
    open(fscript, "w", encoding="utf-8").write("\n;\n".join(vparts) + "\n")

    max_src_end = max(s["end"] for s in segments) + 2.0
    p = sh(["ffmpeg", "-y", "-v", "error",
            "-extra_hw_frames", str(R.EXTRA_HW), "-vaapi_device", R.VAAPI_DEVICE,
            "-to", f"{max_src_end:.3f}", "-i", content_src,
            "-i", redub_wav,
            "-filter_complex_script", fscript,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", R.VA_CODEC, "-global_quality", str(R.VA_QP),
            "-pix_fmt", "yuv420p", "-g", str(R.GOP), "-keyint_min", "25",
            "-c:a", "aac", "-b:a", "160k", "-ar", str(SR), "-ac", "2",
            "-movflags", "+faststart", out_body_mp4], text=True)
    if p.returncode != 0:
        raise RuntimeError(f"warp_video_to_segments failed:\n{p.stderr[-1500:]}")
    return new_total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--duration", type=float, default=180.0,
                    help="edited seconds to redub (0 = full episode)")
    ap.add_argument("--tts-model", default="voxcpm2-tts-Sapphire",
                    help="llama-swap TTS model ID (voxcpm2-tts-Sapphire, fish-s2-pro-tts-Sapphire, qwen3-tts-1.7b-Sapphire)")
    ap.add_argument("--llm-model", default="daisyrose-27b-IQ3_XXS-ROCm-Sapphire",
                    help="llama-swap LLM model ID for transcript cleanup")
    ap.add_argument("--pace", type=float, default=0.96,
                    help="speaking pace multiplier (0.96 = calm, natural lecture cadence)")
    ap.add_argument("--breath", type=float, default=0.22,
                    help="inter-sentence pause in seconds (default: 0.22s)")
    ap.add_argument("--max-warp", type=float, default=1.45,
                    help="how much faster than real time the video may be played "
                         "to match a short cleaned sentence (1.45 = 45%%)")
    ap.add_argument("--max-pad", type=float, default=1.1,
                    help="longest extra breath added to a short clip instead of "
                         "warping the picture faster than --max-warp")
    ap.add_argument("--swap-url", default="http://127.0.0.1:8080")
    ap.add_argument("--stt-url", default="http://127.0.0.1:8002/v1/audio/transcriptions")
    ap.add_argument("--out-video", default=None,
                    help="output MP4 path (default: render/final_redub.mp4)")
    PR.add_episode_flag(ap)
    a = ap.parse_args()
    PR.apply_episode_flag(a.episode)
    print(PR.banner("redub_voice"))

    _, top, meta = R.load()
    src_mp4 = R.source_file(meta)
    audio_cut = R.audio_wav()
    total_dur = top["edited_duration"]
    if a.duration > 0:
        total_dur = min(a.duration, total_dur)

    work_dir = PR.work("redub")
    os.makedirs(work_dir, exist_ok=True)

    # 1. Extract calm reference voice
    ref_wav, ref_text, ref_info = extract_reference_voice(
        src_mp4, PR.work("speech.json"), PR.work("rms.npy"),
        PR.work("voice_ref"))
    ref_b64 = base64.b64encode(open(ref_wav, "rb").read()).decode("ascii")
    print(f"1. Reference voice: {ref_wav} ({ref_info['duration_sec']}s @ "
          f"source t={ref_info['source_start_sec']}s, wps={ref_info.get('words_per_sec')}, "
          f"density={ref_info['speech_density']})")
    print(f"   Transcript: {ref_text!r}")

    # 2. Segment and transcribe with Parakeet-Ultra
    windows = build_utterance_windows(audio_cut, total_dur)
    print(f"2. Transcribing {len(windows)} utterance windows ({total_dur:.1f}s) via Parakeet-Ultra...")
    segments = []
    for idx, (s, e) in enumerate(windows):
        seg_wav = os.path.join(work_dir, f"src_{idx:04d}.wav")
        sh(["ffmpeg", "-y", "-v", "error", "-ss", str(s), "-t", str(round(e - s, 3)),
            "-i", audio_cut, "-ar", "16000", "-ac", "1", seg_wav], check=True)
        raw_txt = stt_transcribe(seg_wav, a.stt_url)
        segments.append({"id": idx, "start": s, "end": e, "raw": raw_txt})
        print(f"   [{idx:02d}] {s:6.1f}..{e:6.1f}s ({e - s:4.1f}s): {raw_txt}")

    # 3. Polish with LLM via llama-swap
    print(f"3. Polishing transcript via {a.llm_model} on {a.swap_url}...")
    for b0 in range(0, len(segments), 15):
        batch = segments[b0:b0 + 15]
        llm_polish_batch(batch, f"{a.swap_url}/v1/chat/completions", a.llm_model)
    for s in segments:
        print(f"   [{s['id']:02d}] CLEAN: {s['clean']}")

    # 4. Synthesize each segment at natural pace + tight breath (no slot padding!)
    print(f"4. Synthesizing cloned voice via {a.tts_model} (pace={a.pace}x, breath={a.breath}s)...")
    pcm_chunks = []
    t_synth0 = time.time()
    redub_cursor = 0.0
    for s in segments:
        idx = s["id"]
        orig_dur = round(s["end"] - s["start"], 2)
        tts_wav = os.path.join(work_dir, f"tts_{idx:04d}.wav")
        if not s["clean"].strip():
            exact_dur = 0.40
            pcm = np.zeros((int(round(exact_dur * SR)), 2), dtype="<i2")
            rt_txt = ""
        else:
            tts_synthesize(s["clean"], ref_b64, ref_text, tts_wav,
                           f"{a.swap_url}/v1/audio/speech", a.tts_model, seed=100 + idx)
            rt_txt = stt_transcribe(tts_wav, a.stt_url)
            # The video slice is warped to the clip length.  Cap that warp at
            # --max-warp and let the clip grow into a slightly longer breath
            # instead, so a short cleaned sentence does not fast-forward the
            # picture (a 3x warp is unwatchable, and it was reachable before).
            min_total = orig_dur / a.max_warp
            pcm, exact_dur = prepare_natural_clip(
                tts_wav, pace=a.pace, breath_sec=a.breath, sr=SR,
                min_total=min_total, max_pad=a.max_pad)
        s["tts_dur"] = exact_dur
        s["redub_start"] = round(redub_cursor, 2)
        redub_cursor += exact_dur
        s["redub_end"] = round(redub_cursor, 2)
        s["video_speedup"] = round(orig_dur / exact_dur, 2)
        s["roundtrip_stt"] = rt_txt
        print(f"   [{idx:02d}] orig_video={orig_dur:4.1f}s -> natural_voice={exact_dur:4.1f}s "
              f"(video_warp={s['video_speedup']:4.2f}x) | STT: {rt_txt}")
        pcm_chunks.append(pcm)
    synth_wall = round(time.time() - t_synth0, 2)

    full_pcm = np.vstack(pcm_chunks)
    redub_wav = PR.render("audio_redub.wav")
    with wave.open(redub_wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(full_pcm.tobytes())
    new_total_dur = round(len(full_pcm) / SR, 2)
    print(f"   Wrote {redub_wav}: {total_dur:.1f}s compacted to {new_total_dur:.2f}s "
          f"with zero dead pauses (wall={synth_wall}s)")

    # 5. Measure voice cloning quality metrics
    metrics = measure_voice_metrics(redub_wav, ref_wav)
    print(f"5. Voice metrics: {json.dumps(metrics)}")

    # 6. Time-warp video per segment to match natural voice & mux
    out_video = a.out_video or PR.render("final_redub.mp4")
    # Always slice the REAL body, never content_test.mp4: that file is whatever
    # the last `render.py --test` produced, and reusing it silently redubs an old
    # layout (measured: the redub kept the pre-redesign header with the total
    # duration, because a 180 s slice fit inside the stale 427 s test render).
    content_src = PR.render("content.mp4")
    need_render = True
    if os.path.exists(content_src):
        p = sh(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", content_src], text=True)
        try:
            if float(p.stdout.strip()) >= total_dur - 1.0:
                need_render = False
        except Exception:
            pass
    if need_render:
        print(f"   Rendering base content slice ({total_dur:.1f}s) first...")
        # convert edited total_dur back to approximate source duration for --test
        cuts = json.load(open(PR.edit("cuts.json"), encoding="utf-8"))
        acc = 0.0
        src_cutoff = total_dur
        for ks, ke in cuts["kept"]:
            if acc + (ke - ks) >= total_dur:
                src_cutoff = ks + (total_dur - acc)
                break
            acc += ke - ks
        R.content(src_cutoff if a.duration > 0 else 0.0)

    body_redub = PR.render("content_redub.mp4")
    print(f"6. Time-warping video segments ({total_dur:.1f}s -> {new_total_dur:.2f}s) to match natural voice...")
    warp_video_to_segments(content_src, segments, redub_wav, body_redub)

    intro_mp4 = PR.render("intro.mp4")
    outro_mp4 = PR.render("outro.mp4")
    if not os.path.exists(intro_mp4):
        R.intro(meta)
    if not os.path.exists(outro_mp4):
        R.outro(meta)

    concat_lst = PR.render("concat_redub.txt")
    open(concat_lst, "w").write(
        "file 'intro.mp4'\nfile 'content_redub.mp4'\nfile 'outro.mp4'\n")
    sh(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", concat_lst, "-c", "copy", "-movflags", "+faststart", out_video],
       check=True)
    print(f"   Redubbed video ready -> {out_video}")

    report = {
        "episode": PR.episode_name(),
        "tts_model": a.tts_model,
        "llm_model": a.llm_model,
        "pace_multiplier": a.pace,
        "inter_sentence_breath_sec": a.breath,
        "original_edited_seconds": round(total_dur, 2),
        "compacted_redub_seconds": new_total_dur,
        "synthesis_wall_seconds": synth_wall,
        "reference_voice": ref_info,
        "voice_metrics": metrics,
        "segments": segments,
        "output_video": out_video
    }
    rep_path = PR.edit("redub_report.json")
    json.dump(report, open(rep_path, "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(f"   Report written -> {rep_path}")


if __name__ == "__main__":
    main()
