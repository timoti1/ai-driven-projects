#!/usr/bin/env python3
"""Full narration with ONE fixed voice (library voice higgs_lecteur via OpenAI API).
Per sentence, SENT_GAP/PARA_GAP паузы (0.85/1.0s), TEMPO=1.25, scene wavs + narration_meta.json."""
import json, os, re, time, urllib.request, wave, subprocess, hashlib
import numpy as np

# TTS_API lets an episode run against a standalone audiocpp_server (e.g. a
# CPU-backend instance on port 45397) when the speech-studio Vulkan server
# cannot allocate: both RX 9070s sit at ~99% VRAM under llama-swap.
API = os.environ.get("TTS_API", "http://127.0.0.1:8797/v1/audio/speech")
C = os.path.abspath(os.environ.get(
    "CONDENSED_DIR",
    "/media/timoti/Storage/Work/vidproj/episodes/01-etl/work/condensed"))
VOICE = os.environ.get("VOICE", "higgs_lecteur2")
TAG = os.environ.get("TAG", "lecteur2")
# «строгий офисный» режим: higgs по умолчанию temp=0.7 (живая подача).
# Для спокойной деловой начитки задаём TTS_TEMP=0.45..0.55, TTS_TOP_P=0.8..0.9.
TTS_TEMP = os.environ.get("TTS_TEMP", "")
TTS_TOP_P = os.environ.get("TTS_TOP_P", "")
TTS_TOP_K = os.environ.get("TTS_TOP_K", "")
# higgs при низкой температуре иногда зацикливается и упирается в дефолтные
# 2048 токенов (HTTP 500); API принимает max_tokens пер-запросом.
TTS_MAX_TOKENS = os.environ.get("TTS_MAX_TOKENS", "4096")
# Паузы: +0.5s к прежним значениям (решение пользователя 2026-12-14):
# между предложениями перечислений 0.85s, между абзацами 1.0s.
SENT_GAP = float(os.environ.get("SENT_GAP", "0.85"))
PARA_GAP = float(os.environ.get("PARA_GAP", "1.0"))
# TEMPO=1.25 — утверждённый темп выпуска (решение пользователя 2026-12-14:
# «ускоренный темп» был артефактом 24-кГц тейков, не темпа).
TEMPO = float(os.environ.get("TEMPO", "1.25"))
# Латинские аббревиатуры higgs читает с ошибками (ETL проглатывает, ELT → «Лт»;
# ASR-проверка 2026-12-14). Для синтеза подменяем на фонетическую запись;
# на экране остаются латинские буквы (script.json не меняется).
SPOKEN_MAP = [(re.compile(r"\bETL\b"), "И-ти-эль"),
              (re.compile(r"\bELT\b"), "И-эл-ти")]


def spoken(text):
    for pat, rep in SPOKEN_MAP:
        text = pat.sub(rep, text)
    return text
EQ = ("highpass=f=70,equalizer=f=3000:t=h:w=0.5:g=5,"
      "equalizer=f=5500:t=q:w=1.0:g=3,volume=2.0dB,alimiter=limit=0.89")
SR = 48000

KEY_VER = os.environ.get("KEY_VER", "3")


def synth(text, cache_dir):
    text = spoken(text)  # ключ и запрос — по фонетической записи
    # KEY_VER=1 — старая формула lib|VOICE|text (стабильные теки дек 11);
    # KEY_VER=3 — с параметрами сэмплирования (текущая)
    if KEY_VER == "1":
        key = hashlib.md5(f"lib|{VOICE}|{text}".encode()).hexdigest()[:12]
    else:
        key = hashlib.md5(f"lib|{VOICE}|{TTS_TEMP}|{TTS_TOP_P}|{TTS_TOP_K}|{TTS_MAX_TOKENS}|{text}".encode()).hexdigest()[:12]
    cache = f"{cache_dir}/sent_{TAG}_{key}.wav"
    if os.path.exists(cache):
        with wave.open(cache) as w:
            sr_c = w.getframerate()
            pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
        if sr_c != SR:
            # кэш обязан быть 48 кГц; иначе сцена играет фразу вдвое быстрее
            # и вдвое выше (инцидент 2026-12-14: теки из curl-ретраев были 24 кГц)
            n_old = len(pcm); n_new = int(n_old * SR / sr_c)
            idx = np.linspace(0, n_old - 1, n_new)
            lo = np.floor(idx).astype(int); hi = np.minimum(lo + 1, n_old - 1)
            frac = (idx - lo).astype(np.float32)
            pcm = np.clip(pcm[lo] * (1 - frac) + pcm[hi] * frac,
                          -32768, 32767).astype(np.int16)
        return pcm
    req_body = {"model": "higgs", "voice": VOICE, "input": text,
                "response_format": "wav"}
    if TTS_TEMP:
        req_body["temperature"] = float(TTS_TEMP)
    if TTS_TOP_P:
        req_body["top_p"] = float(TTS_TOP_P)
    if TTS_TOP_K:
        req_body["top_k"] = int(TTS_TOP_K)
    if TTS_MAX_TOKENS:
        req_body["max_tokens"] = int(TTS_MAX_TOKENS)
    body = json.dumps(req_body).encode()
    for attempt in range(8):
        try:
            t0 = time.time()
            req = urllib.request.Request(API, data=body,
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=600) as r:
                pcm_bytes = r.read()
            # wav bytes -> int16 mono 48k
            import io
            with wave.open(io.BytesIO(pcm_bytes)) as w:
                sr = w.getframerate()
                pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
            if len(pcm) / sr > 60:
                # битый тейк (зацикливание генерации): не кэшируем
                raise RuntimeError(f"corrupt take {len(pcm)/sr:.0f}s")
            if sr != SR:
                n_old = len(pcm); n_new = int(n_old * SR / sr)
                idx = np.linspace(0, n_old - 1, n_new)
                lo = np.floor(idx).astype(int); hi = np.minimum(lo + 1, n_old - 1)
                frac = (idx - lo).astype(np.float32)
                pcm = np.clip(pcm[lo] * (1 - frac) + pcm[hi] * frac, -32768, 32767).astype(np.int16)
            with wave.open(cache, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
                w.writeframes(pcm.tobytes())
            print(f"  [{time.time()-t0:.0f}s] {len(pcm)/SR:.1f}s {text[:55]}", flush=True)
            return pcm
        except Exception as e:
            detail = ""
            try:
                detail = e.read().decode()[:200]  # тело HTTP 500 для диагностики
            except Exception:
                pass
            print(f"  retry {attempt+1}: {str(e)[:90]} {detail}", flush=True)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"failed: {text[:60]}")

def split_sents(text):
    return [s for s in re.split(r"(?<=[.!?…])\s+", text.strip()) if s]

def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    cache_dir = f"{C}/tts"
    outdir = f"{cache_dir}/full_{TAG}"
    os.makedirs(outdir, exist_ok=True)
    meta = {"engine": "speech-studio:higgs", "voice": VOICE, "tag": TAG, "scenes": []}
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
        subprocess.run(["ffmpeg", "-y", "-i", rawp, "-af", f"atempo={TEMPO},{EQ}",
                        "-ar", str(SR), "-ac", "1", final], check=True, capture_output=True)
        fd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
            "format=duration", "-of", "csv=p=0", final], capture_output=True, text=True).stdout)
        os.remove(rawp)
        # scale offsets to the tempo-adjusted timeline so visuals match the audio
        scaled = [round(o / TEMPO, 3) for o in para_offsets]
        meta["scenes"].append({"id": s["id"], "wav": final, "duration": fd,
                               "para_offsets": scaled, "n_paras": len(s["paras"])})
        total += fd
        print(f"scene {s['id']}: {fd:.1f}s", flush=True)
    meta["total"] = total
    with open(f"{outdir}/narration_meta.json", "w") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)
    print(f"TOTAL {TAG}: {total:.1f}s = {total/60:.1f} min")

if __name__ == "__main__":
    main()
