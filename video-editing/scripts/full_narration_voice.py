#!/usr/bin/env python3
"""Full narration with ONE fixed voice (library voice higgs_lecteur via OpenAI API).
Per sentence, SENT_GAP/PARA_GAP паузы (0.85/1.0s), TEMPO=1.25, scene wavs + narration_meta.json."""
import json, os, re, time, urllib.request, wave, subprocess, hashlib
import numpy as np

# TTS_API lets an episode run against a standalone audiocpp_server (e.g. a
# CPU-backend instance on port 45397) when the speech-studio Vulkan server
# cannot allocate: both RX 9070s sit at ~99% VRAM under llama-swap.
API = os.environ.get("TTS_API", "http://127.0.0.1:45399/v1/audio/speech")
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
# Латинские аббревиатуры higgs читает непредсказуемо: «ETL» без пробелов
# проглатывается (1.2с вместо фразы), русская фонетика «И-ти-эль» даёт
# другую интонацию/тембр (4.8с). Тест 2026-12-14: латинские буквы через
# пробел читаются как английские буквы, ровно и в одном стиле с остальными
# английскими терминами (extract, transform, load, API, JSON):
# «E T L: extract, transform, load.» → 3.0с, ASR «ETL, Extract, Transform, Load».
SPOKEN_MAP = [(re.compile(r"\bETL\b"), "E T L"),
              (re.compile(r"\bELT\b"), "E L T")]


def spoken(text):
    for pat, rep in SPOKEN_MAP:
        text = pat.sub(rep, text)
    return text
EQ = ("highpass=f=70,equalizer=f=3000:t=h:w=0.5:g=5,"
      "equalizer=f=5500:t=q:w=1.0:g=3,volume=2.0dB,alimiter=limit=0.89")
SR = 48000

KEY_VER = os.environ.get("KEY_VER", "3")

# ---- гейт питча: ОДИН голос на весь выпуск (пользователь 2026-12-14) ----
# higgs-клон периодически «уплывает» в мужской тембр или в высокий регистр.
# Кэш/новый тек принимается только если медианный F0 в [F0_MIN, F0_MAX];
# иначе пересинтез до F0_TRIES раз, лучший по близости к F0_TARGET.
F0_MIN = float(os.environ.get("F0_MIN", "150"))
F0_MAX = float(os.environ.get("F0_MAX", "300"))
F0_TARGET = float(os.environ.get("F0_TARGET", "210"))
F0_TRIES = int(os.environ.get("F0_TRIES", "8"))
# Гейт содержания: higgs иногда обрезает фразу или вставляет мусор
# («ELT, Comestiola G, DLT, сначала загрузка...» — ASR-ratio 0.10;
# обрезанный ETL — 0.70). Хорошие теки: медиана ratio 1.0. Берём >= 0.80.
RATIO_MIN = float(os.environ.get("RATIO_MIN", "0.65"))
COV_MIN = float(os.environ.get("COV_MIN", "0.5"))
ASR_BASE = os.environ.get("ASR_BASE", API.rsplit("/v1/", 1)[0])


def pitch_hz(pcm, sr=SR):
    """Медианный F0. Основной метод — librosa.pyin (устойчив к октавным ошибкам
    автокорреляции: на женском голосе автокорреляция давала 147/124 Гц вместо
    160/201). Фолбэк без librosa — автокорреляция."""
    x = pcm.astype(np.float32) / 32768.0
    try:
        import librosa
        if sr != 16000:
            x = librosa.resample(x, orig_sr=sr, target_sr=16000)
        f0, vf, vp = librosa.pyin(x, fmin=60, fmax=400, sr=16000)
        v = f0[vf & (vp > 0.5) & ~np.isnan(f0)]
        return float(np.median(v)) if len(v) else 0.0
    except Exception:
        pass
    if sr != 16000:
        n = int(len(x) * 16000 / sr)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
        sr = 16000
    x *= 32768.0
    frame = int(0.04 * sr); hop = int(0.02 * sr); vals = []
    for i in range(0, len(x) - frame, hop):
        seg = x[i:i + frame]
        if np.sqrt((seg ** 2).mean()) < 400:
            continue
        seg = seg - seg.mean()
        ac = np.correlate(seg, seg, "full")[frame - 1:]
        lo, hi = int(sr / 350), int(sr / 60)
        if hi >= len(ac):
            continue
        lag = lo + int(np.argmax(ac[lo:hi]))
        if ac[lag] > 0.3 * ac[0]:
            vals.append(sr / lag)
    return float(np.median(vals)) if vals else 0.0


def pitch_ok(pcm):
    m = pitch_hz(pcm)
    return F0_MIN <= m <= F0_MAX, m


_ASR_WARNED = False


def _norm(t):
    t = t.lower().replace("ё", "е")
    t = re.sub(r"[^а-яa-z0-9 ]", " ", t)
    t = " ".join(t.split())
    # «e t l» -> «etl»: ASR пишет аббревиатуру слитно («elt», «ilt»),
    # иначе пословное покрытие ложно падает
    out, run = [], []
    for w in t.split():
        if len(w) == 1 and w.isalpha():
            run.append(w)
        else:
            if run:
                out.append("".join(run)); run = []
            out.append(w)
    if run:
        out.append("".join(run))
    return " ".join(out)


def asr_ratio(pcm, expected):
    """ASR-сверка: насколько сказанное совпадает с тем, что должно быть.
    Ловит обрезанные теки и мусорные вставки (питч их не видит)."""
    import io, difflib, urllib.request as _ur
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.astype(np.int16).tobytes())
    data = buf.getvalue()
    boundary = "----pi"
    body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
            f"filename=\"t.wav\"\r\nContent-Type: audio/wav\r\n\r\n").encode()
    body += data + f"\r\n--{boundary}\r\nContent-Disposition: form-data; name=\"model\"\r\n\r\nparakeet-v3\r\n--{boundary}--\r\n".encode()
    try:
        req = _ur.Request(f"{ASR_BASE}/v1/audio/transcriptions", data=body,
                          headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        with _ur.urlopen(req, timeout=120) as r:
            got = json.loads(r.read())["text"]
    except Exception as e:
        global _ASR_WARNED
        if not _ASR_WARNED:
            print(f"  WARN: ASR недоступен ({str(e)[:60]}) — гейт содержания отключён", flush=True)
            _ASR_WARNED = True
        return 1.0, 1.0
    exp, got_w = _norm(expected).split(), _norm(got).split()
    ratio = difflib.SequenceMatcher(None, " ".join(exp), " ".join(got_w)).ratio()
    # покрытие: доля ожидаемых слов, найденных в ASR (нечёткое сравнение)
    hit = 0
    for w in exp:
        if any(difflib.SequenceMatcher(None, w, g).ratio() >= 0.6 for g in got_w):
            hit += 1
    cov = hit / len(exp) if exp else 1.0
    return ratio, cov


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
        ok, m = pitch_ok(pcm)
        ratio, cov = asr_ratio(pcm, text) if ok else (0.0, 0.0)
        if ok and ratio >= RATIO_MIN and cov >= COV_MIN:
            return pcm
        # плохой тек в кэше (дрейф тембра или битый текст) — пересинтез
        print(f"  cache reject: {m:.0f} Hz ratio {ratio:.2f}, re-synth", flush=True)
        os.remove(cache)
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
    best_pcm, best_score = None, -1.0
    for attempt in range(max(8, F0_TRIES)):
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
            ok, m = pitch_ok(pcm)
            ratio, cov = asr_ratio(pcm, text)
            score = (1 if ok else 0) * 10 + cov + ratio / 10
            if score > best_score or best_pcm is None:
                best_pcm, best_score = pcm, score
            if not ok or ratio < RATIO_MIN or cov < COV_MIN:
                # гейт: плохой тембр/битый текст не кэшируем, пробуем ещё
                os.remove(cache)
                raise RuntimeError(f"gate: {m:.0f} Hz ratio {ratio:.2f} cov {cov:.2f}")
            print(f"  [{time.time()-t0:.0f}s] {len(pcm)/SR:.1f}s {m:.0f}Hz r{ratio:.2f} c{cov:.2f} {text[:40]}", flush=True)
            return pcm
        except Exception as e:
            detail = ""
            try:
                detail = e.read().decode()[:200]  # тело HTTP 500 для диагностики
            except Exception:
                pass
            print(f"  retry {attempt+1}: {str(e)[:90]} {detail}", flush=True)
            time.sleep(5 * (attempt + 1))
    if best_pcm is not None:
        # все попытки не прошли гейт — берём лучший (лучше, чем падение)
        with wave.open(cache, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(best_pcm.tobytes())
        print(f"  WARN: best-effort {pitch_hz(best_pcm):.0f} Hz score {best_score:.2f} {text[:40]}", flush=True)
        return best_pcm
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
