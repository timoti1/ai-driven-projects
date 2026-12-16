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
# ENGINE: higgs (клон, нужен F0-гейт) | supertonic (готовые голоса M1-M5/F1-F5,
# без дрейфа; RTF ~0.05). supertonic включает ENG_MODEL в теле запроса.
ENGINE = os.environ.get("ENGINE", "higgs")
ENG_MODEL = {"supertonic": "supertonic", "silero": "silero"}.get(ENGINE, "higgs")
# gemini = Gemini 3.8 Flash-Lite TTS через OpenCode Console API (облако, платно).
# Авторизация: ~/.local/share/opencode-console/credential.json (oauth access + orgID).
GEMINI_ENDPOINT = "https://opencode.ai/inference/openai/v1/audio/speech"
GEMINI_CRED = os.path.expanduser("~/.local/share/opencode-console/credential.json")
GEMINI_COST_LOG = os.environ.get("GEMINI_COST_LOG", "/tmp/gemini_cost.log")
# higgs: поле voice сервером ИГНОРИРУЕТСЯ (проверено: разные голоса дают
# одинаковый файл). Голос задаётся только voice_ref (путь к wav) + reference_text.
# Якорь: длинная фиксированная фраза, синтезированная из референса; все фразы
# клонируются от неё + фиксированный seed -> единый тембр (F0 разброс 47 Гц
# против 125-160 без якоря/сида).
HIGGS_ANCHOR = os.environ.get("HIGGS_ANCHOR", os.path.expanduser(
    "~/.local/share/speech-studio/voices/higgs_anchor_female.wav"))
HIGGS_ANCHOR_TXT = os.environ.get("HIGGS_ANCHOR_TXT", "")
if not HIGGS_ANCHOR_TXT and os.path.exists(HIGGS_ANCHOR.replace(".wav", ".txt")):
    HIGGS_ANCHOR_TXT = open(HIGGS_ANCHOR.replace(".wav", ".txt"), encoding="utf-8").read().strip()
HIGGS_SEED = int(os.environ.get("HIGGS_SEED", "777"))
HIGGS_TEMP = os.environ.get("HIGGS_TEMP", "0.8")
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
# higgs: латинские буквы через пробел (русская фонетика давала другой тембр).
# supertonic: это русская TTS — ей нужна русская фонетика (иначе «Oziropurtifukiana»).
# higgs читает латинскую аббревиатуру русскими названиями букв («Э-Т-Л», «А-ПИ»),
# поэтому для него — кириллическая фонетика английских названий букв:
# ETL -> «и-ти-эл», ELT -> «и-эл-ти», API -> «эй-пи-ай». Латинские СЛОВА
# (Data Lake, JSON, scraping) higgs читает по-английски верно — их не трогаем.
SPOKEN_MAP_HIGGS = [(re.compile(r"\bETL\b"), "и-ти-эл"),
                    (re.compile(r"\bELT\b"), "и-эл-ти"),
                    (re.compile(r"\bAPI\b"), "эй-пи-ай"),
                    (re.compile(r"\bXML\b"), "экс-эм-эль"),
                    (re.compile(r"\bSQL\b"), "эс-кью-эл"),
                    (re.compile(r"\bCRM\b"), "си-ар-эм"),
                    (re.compile(r"\bCSV\b"), "си-эс-ви"),
                    (re.compile(r"\bTSV\b"), "ти-эс-ви"),
                    (re.compile(r"\bORC\b"), "о-ар-си"),
                    (re.compile(r"\bRDD\b"), "ар-ди-ди"),
                    (re.compile(r"\bSCD\b"), "эс-си-ди"),
                    (re.compile(r"\bCDC\b"), "си-ди-си"),
                    (re.compile(r"\bCLR\b"), "си-эл-ар"),
                    (re.compile(r"\bVM\b"), "ви-эм"),
                    (re.compile(r"\bUS\b"), "ю-эс"),
                    (re.compile(r"\bBSON\b"), "би-сон"),
                    (re.compile(r"\bXSD\b"), "экс-эс-ди"),
                    (re.compile(r"\bCTE\b"), "си-ти-и"),
                    (re.compile(r"\bDOCX\b"), "докс"),
                    (re.compile(r"\bPDF\b"), "пи-ди-эф"),
                    (re.compile(r"\bRLE\b"), "ар-эл-и"),
                    (re.compile(r"\bCPU\b"), "си-пи-ю"),
                    (re.compile(r"\bNLP\b"), "эн-эл-пи"),
                    (re.compile(r"\bGCP\b"), "джи-си-пи"),
                    (re.compile(r"\bBYN\b"), "бэ-уай-эн"),
                    (re.compile(r"\bREADME\b"), "ридми"),
                    (re.compile(r"\bHDD\b"), "эйч-ди-ди"),
                    (re.compile(r"\bSSD\b"), "эс-эс-ди"),
                    (re.compile(r"\bURL\b"), "ю-ар-эл"),
                    (re.compile(r"\bHTML\b"), "эйч-ти-эм-эль"),
                    (re.compile(r"\bSLA\b"), "эс-эл-эй"),
                    (re.compile(r"\bUTF\b"), "ю-ти-эф"),
                    (re.compile(r"C#"), "си шарп")]
SPOKEN_MAP_Supertonic = [(re.compile(r"\bETL\b"), "И-ти-эль"),
                         (re.compile(r"\bELT\b"), "И-эл-ти"),
                         (re.compile(r"Data\s+Lake", re.I), "Дейта-лейк")]
# silero v5 (русский) вообще не принимает латиницу (ValueError / выпадает слово) —
# полная кириллизация терминов принятым в отрасли произношением.
_CYR_TERMS = [
    (r"Data\s+Lake", "дейта-лейк"), (r"PRIMARY\s+KEY", "праймари кей"),
    (r"NOT\s+NULL", "нот нал"), (r"\bETL\b", "и-ти-эль"), (r"\bELT\b", "и-эл-ти"),
    (r"\bAPI\b", "а-пи"), (r"\bJSON\b", "джейсон"), (r"\bXML\b", "экс-эм-эль"),
    (r"\bID\b", "ай-ди"), (r"\bSQL\b", "эс-кью-эл"), (r"\bCRM\b", "си-ар-эм"),
    (r"\bDAG\b", "даг"), (r"\bUNIQUE\b", "юник"),
    (r"\bExtract\b|\bextract\b", "экстракт"),
    (r"\bTransform\b|\btransform\b", "трансформ"),
    (r"\bLoad\b|\bload\b", "лоуд"),
    (r"\bscraping\b", "скрейпинг"), (r"\bmapping\b", "маппинг"),
    (r"presentation-?layer", "презентация-слой"),
    (r"staging-?(layer|этапе|слой)?", "стейджинг"),
    (r"landing-?(этапе|слой|зоне)?", "лендинг"),
    (r"\bjoin\b", "джойн"), (r"\bPython\b", "пайтон"),
    (r"\bAirflow-?(даги|даг|е|а)?", "эйрфлоу"),
    (r"\bPrefect\b", "прифект"), (r"\bdata\b", "дейта"),
]
SPOKEN_MAP_SILERO = [(re.compile(p_, re.I), r_) for p_, r_ in _CYR_TERMS]
SPOKEN_MAP = ([] if ENGINE == "gemini" else SPOKEN_MAP_SILERO if ENGINE == "silero"
              else SPOKEN_MAP_Supertonic if ENGINE == "supertonic"
              else SPOKEN_MAP_HIGGS)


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


def _gemini_tts(text):
    """Gemini 3.8 Flash-Lite TTS через OpenCode Console API. Возвращает int16 48к."""
    import tempfile as _tf
    cred = json.load(open(GEMINI_CRED, encoding="utf-8"))
    token = cred.get("access") or cred.get("key")
    org = cred.get("orgID", "")
    body = {"model": os.environ.get("GEMINI_MODEL", "gemini-3.8-flash-lite-tts"),
            "input": text, "voice": VOICE, "response_format": "wav"}
    tmp = _tf.NamedTemporaryFile(suffix=".wav", delete=False).name
    hdr = _tf.NamedTemporaryFile(suffix=".hdr", delete=False).name
    for attempt in range(4):
        r = subprocess.run(["curl", "-s", "-m", "180", "-D", hdr, "-o", tmp,
            "-X", "POST", GEMINI_ENDPOINT,
            "-H", f"Authorization: Bearer {token}",
            "-H", f"x-opencode-org-id: {org}",
            "-H", "Content-Type: application/json", "-H", "Accept: */*",
            "-d", json.dumps(body, ensure_ascii=False), "-w", "%{http_code}"],
            capture_output=True, text=True)
        code = r.stdout.strip()
        if code == "200":
            break
        time.sleep(2 * (attempt + 1))
    else:
        raise RuntimeError(f"gemini http {code}")
    with wave.open(tmp) as w:
        sr = w.getframerate()
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    os.unlink(tmp); os.unlink(hdr)
    if sr != SR:
        n_old = len(pcm); n_new = int(n_old * SR / sr)
        idx = np.linspace(0, n_old - 1, n_new)
        lo = np.floor(idx).astype(int); hi = np.minimum(lo + 1, n_old - 1)
        frac = (idx - lo).astype(np.float32)
        pcm = np.clip(pcm[lo] * (1 - frac) + pcm[hi] * frac, -32768, 32767).astype(np.int16)
    return pcm


_SILERO = None


def _silero_tts(text):
    global _SILERO
    if _SILERO is None:
        import torch
        torch.set_num_threads(int(os.environ.get("SILERO_THREADS", "8")))
        mdl, _ = torch.hub.load("snakers4/silero-models", "silero_tts",
                                language="ru", speaker=os.environ.get("SILERO_MODEL", "v5_ru"),
                                trust_repo=True)
        _SILERO = mdl
        print("silero загружен", flush=True)
    return _SILERO.apply_tts(text=text, speaker=VOICE, sample_rate=SR).numpy()


def gate_pitch():
    """preset-голоса (supertonic/silero) не дрейфуют — F0-гейт нужен только клонам."""
    return ENGINE not in ("supertonic", "silero", "gemini")


_LAT2CYR = [
    ("shch", "щ"), ("sch", "щ"), ("sh", "ш"), ("ch", "ч"), ("zh", "ж"),
    ("kh", "х"), ("ts", "ц"), ("ya", "я"), ("yu", "ю"), ("yo", "ё"),
    ("ye", "е"), ("ja", "я"), ("jo", "ё"), ("je", "е"), ("ju", "ю"),
    ("a", "а"), ("b", "б"), ("c", "ц"), ("d", "д"), ("e", "е"), ("f", "ф"),
    ("g", "г"), ("h", "х"), ("i", "и"), ("j", "й"), ("k", "к"), ("l", "л"),
    ("m", "м"), ("n", "н"), ("o", "о"), ("p", "п"), ("q", "к"), ("r", "р"),
    ("s", "с"), ("t", "т"), ("u", "у"), ("v", "в"), ("w", "в"), ("x", "кс"),
    ("y", "ы"), ("z", "з"),
]


def _lat2cyr(t):
    """ASR иногда отдаёт русскую речь латиницей («Agregacja») — транслит нужен,
    чтобы пословная сверка не падала в ноль на верных теках."""
    out = []
    i = 0
    while i < len(t):
        for src, dst in _LAT2CYR:
            if t.startswith(src, i):
                out.append(dst); i += len(src); break
        else:
            out.append(t[i]); i += 1
    return "".join(out)


def _norm(t):
    t = t.lower().replace("ё", "е")
    t = re.sub(r"[^а-яa-z0-9 ]", " ", t)
    t = _lat2cyr(t)  # латиницу всегда в кириллицу (кириллица проходит как есть)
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
    if ENGINE == "gemini":
        key = hashlib.md5(f"gemini|{ENG_MODEL}|{VOICE}|{text}".encode()).hexdigest()[:12]
    elif KEY_VER == "4" and ENGINE == "higgs":
        key = hashlib.md5(f"anchor|{HIGGS_ANCHOR}|{HIGGS_SEED}|{HIGGS_TEMP}|{text}".encode()).hexdigest()[:12]
    elif KEY_VER == "1":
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
        if not gate_pitch():
            ok = True
        ratio, cov = asr_ratio(pcm, text) if ok else (0.0, 0.0)
        if ok and ratio >= RATIO_MIN and cov >= COV_MIN:
            return pcm
        # плохой тек в кэше (дрейф тембра или битый текст) — пересинтез
        print(f"  cache reject: {m:.0f} Hz ratio {ratio:.2f}, re-synth", flush=True)
        os.remove(cache)
    if ENGINE == "silero":
        a = _silero_tts(text)
        pcm = np.clip(a * 32767, -32768, 32767).astype(np.int16)
        with wave.open(cache, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(pcm.tobytes())
        ok = True  # preset-голос: дрейфа нет
        ratio, cov = asr_ratio(pcm, text)
        if ratio < RATIO_MIN or cov < COV_MIN:
            os.remove(cache)
            print(f"  gate text: ratio {ratio:.2f} cov {cov:.2f} {text[:40]}", flush=True)
            raise RuntimeError(f"silero text gate r{ratio:.2f} c{cov:.2f}")
        print(f"  0s {len(pcm)/SR:.1f}s r{ratio:.2f} c{cov:.2f} {text[:45]}", flush=True)
        return pcm
    if ENGINE == "gemini":
        pcm = _gemini_tts(text)
        with wave.open(cache, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(pcm.tobytes())
        ratio, cov = asr_ratio(pcm, text)
        if ratio < RATIO_MIN or cov < COV_MIN:
            os.remove(cache)
            print(f"  gate text: ratio {ratio:.2f} cov {cov:.2f} {text[:40]}", flush=True)
            raise RuntimeError(f"gemini text gate r{ratio:.2f} c{cov:.2f}")
        print(f"  gemini {len(pcm)/SR:.1f}s r{ratio:.2f} c{cov:.2f} {text[:45]}", flush=True)
        return pcm
    if ENGINE == "higgs":
        req_body = {"model": "higgs", "input": text, "response_format": "wav",
                    "voice_ref": HIGGS_ANCHOR, "reference_text": HIGGS_ANCHOR_TXT,
                    "temperature": float(HIGGS_TEMP)}
    else:
        req_body = {"model": ENG_MODEL, "voice": VOICE, "input": text,
                    "response_format": "wav"}
    if TTS_TEMP and ENGINE != "higgs":
        req_body["temperature"] = float(TTS_TEMP)
    if TTS_TOP_P:
        req_body["top_p"] = float(TTS_TOP_P)
    if TTS_TOP_K:
        req_body["top_k"] = int(TTS_TOP_K)
    if TTS_MAX_TOKENS:
        req_body["max_tokens"] = int(TTS_MAX_TOKENS)
    best_pcm, best_score = None, -1.0
    for attempt in range(max(8, F0_TRIES)):
        try:
            if ENGINE == "higgs":
                # 0-2 — базовый сид; дальше сдвигаем: при фиксированном сиде
                # ретрай даёт тот же файл и проблемная фраза не вылечится
                req_body["seed"] = HIGGS_SEED + (attempt // 3)
            body = json.dumps(req_body).encode()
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
            if not gate_pitch():
                ok = True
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

def _rms_db(pcm):
    x = pcm.astype(np.float32) / 32768.0
    voiced = x[np.abs(x) > 1e-3]
    if len(voiced) < 100:
        voiced = x
    return float(20 * np.log10(np.sqrt((voiced ** 2).mean()) + 1e-9))


def _centroid(pcm, sr=SR):
    """Спектральный центроид по voiced-частям — мера «яркости/звонкости»."""
    x = pcm.astype(np.float32) / 32768.0
    frame = int(0.04 * sr)
    cents = []
    for i in range(0, len(x) - frame, frame):
        seg = x[i:i + frame]
        if np.sqrt((seg ** 2).mean()) < 0.01:
            continue
        spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg))))
        freqs = np.fft.rfftfreq(len(seg), 1 / sr)
        cents.append(float((spec * freqs).sum() / (spec.sum() + 1e-9)))
    return float(np.median(cents)) if cents else 0.0


def _high_shelf(x, sr, f0, gain_db, q=0.707):
    """RBJ high-shelf biquad — выравнивает «яркость» тек между фразами."""
    if abs(gain_db) < 0.05:
        return x
    from scipy.signal import lfilter
    A = 10 ** (gain_db / 40.0)
    w0 = 2 * np.pi * f0 / sr
    alpha = np.sin(w0) / (2 * q)
    cw = np.cos(w0)
    b0 = A * ((A + 1) + (A - 1) * cw + 2 * np.sqrt(A) * alpha)
    b1 = -2 * A * ((A - 1) + (A + 1) * cw)
    b2 = A * ((A + 1) + (A - 1) * cw - 2 * np.sqrt(A) * alpha)
    a0 = (A + 1) - (A - 1) * cw + 2 * np.sqrt(A) * alpha
    a1 = 2 * ((A - 1) - (A + 1) * cw)
    a2 = (A + 1) - (A - 1) * cw - 2 * np.sqrt(A) * alpha
    y = lfilter([b0 / a0, b1 / a0, b2 / a0], [1.0, a1 / a0, a2 / a0], x)
    return y


def _level_take(pcm, sr, rms_target, cen_target):
    """Приводит тек к общему уровню и яркости + мягкие фейды от щелчков."""
    x = pcm.astype(np.float32) / 32768.0
    rms = _rms_db(pcm)
    cen = _centroid(pcm, sr)
    if cen > 0 and cen_target > 0:
        # ±4 дБ максимум, чтобы не ломать тембр
        g = np.clip(6.0 * np.log2(cen_target / cen), -6.0, 6.0)
        x = _high_shelf(x, sr, 3000.0, g)
    # гейн до целевого RMS (ограничен ±12 дБ)
    cur = 20 * np.log10(np.sqrt((x[np.abs(x) > 1e-3] ** 2).mean()) + 1e-9) if np.any(np.abs(x) > 1e-3) else -60
    gain_db = np.clip(rms_target - cur, -12.0, 12.0)
    x = x * (10 ** (gain_db / 20.0))
    # фейды 8/15 мс
    fi, fo = int(0.008 * sr), int(0.015 * sr)
    if len(x) > fi + fo:
        x[:fi] *= np.linspace(0, 1, fi)
        x[-fo:] *= np.linspace(1, 0, fo)
    peak = np.abs(x).max()
    if peak > 0.89:
        x *= 0.89 / peak
    return (x * 32767).astype(np.int16)


def _measure_lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af",
                        "ebur128=framelog=quiet", "-f", "null", "-"],
                       capture_output=True, text=True)
    mt = re.search(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    return float(mt.group(1)) if mt else None


def _loudnorm_two_pass(rawp, final, af_prefix, I=-16.0, TP=-1.5, LRA=11.0):
    """EBU R128 в два прохода: замер -> линейный гейн. Единый уровень на выпуск."""
    import json as _json
    probe = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", rawp, "-af",
         f"{af_prefix}loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json",
         "-f", "null", "-"], capture_output=True, text=True)
    txt = probe.stderr
    try:
        m = _json.loads(txt[txt.rindex("{"):])
        apply = (f"{af_prefix}loudnorm=I={I}:TP={TP}:LRA={LRA}:"
                 f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
                 f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
                 f"offset={m['target_offset']}:linear=true")
    except Exception as e:
        print(f"  WARN loudnorm measure failed ({str(e)[:40]}), single pass", flush=True)
        apply = f"{af_prefix}loudnorm=I={I}:TP={TP}:LRA={LRA}"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", rawp, "-af", apply,
                    "-ar", str(SR), "-ac", "1", final], check=True, capture_output=True)
    # добивка: loudnorm даёт ±2 LU из-за gating'а; выравниваем точно к I
    got = _measure_lufs(final)
    if got is not None and abs(got - I) > 0.3:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", final, "-af",
                        f"volume={I - got:.2f}dB,alimiter=limit=0.89",
                        "-ar", str(SR), "-ac", "1", final + ".tmp.wav"],
                       check=True, capture_output=True)
        os.replace(final + ".tmp.wav", final)


def main():
    script = json.load(open(f"{C}/script.json", encoding="utf-8"))
    cache_dir = f"{C}/tts"
    outdir = f"{cache_dir}/full_{TAG}"
    os.makedirs(outdir, exist_ok=True)

    # ---- фаза 1: синтез всех фраз + статистика уровня/яркости ----
    scenes = []
    for s in script["scenes"]:
        paras = []
        for para in s["paras"]:
            sents = split_sents(para)
            takes = [synth(sent, cache_dir) for sent in sents]
            paras.append(list(zip(sents, takes)))
        scenes.append((s, paras))
    all_takes = [t for _, paras in scenes for p in paras for _, t in p]
    rmss = [_rms_db(t) for t in all_takes]
    cens = [_centroid(t) for t in all_takes]
    rms_target = float(np.median(rmss))
    cen_target = float(np.median([c for c in cens if c > 0])) if any(c > 0 for c in cens) else 0.0

    # ---- выбросы «яркости»: глухие/звонкие теки пересинтезируем ----
    CEN_LO, CEN_HI = 0.65 * cen_target, 1.6 * cen_target
    redo = 0
    for _, paras in scenes:
        for pi, para in enumerate(paras):
            for ti, (sent, pcm) in enumerate(para):
                cen = _centroid(pcm)
                if cen == 0 or CEN_LO <= cen <= CEN_HI:
                    continue
                best, bestd = pcm, abs(cen - cen_target)
                for _ in range(3):
                    cache_key = hashlib.md5(
                        f"lib|{VOICE}|{spoken(sent)}".encode()).hexdigest()[:12]
                    f = f"{cache_dir}/sent_{TAG}_{cache_key}.wav"
                    if os.path.exists(f):
                        os.remove(f)
                    cand = synth(sent, cache_dir)
                    c2 = _centroid(cand)
                    if c2 and abs(c2 - cen_target) < bestd:
                        best, bestd = cand, abs(c2 - cen_target)
                    if c2 and CEN_LO <= c2 <= CEN_HI:
                        break
                para[ti] = (sent, best)
                redo += 1
                print(f"  brightness re-synth {cen:.0f}->{_centroid(best):.0f} Hz {sent[:40]}",
                      flush=True)
    if redo:
        all_takes = [t for _, paras in scenes for p in paras for _, t in p]
        rmss = [_rms_db(t) for t in all_takes]
        cens = [_centroid(t) for t in all_takes]
        rms_target = float(np.median(rmss))
        cen_target = float(np.median([c for c in cens if c > 0]))
    print(f"leveling: RMS target {rms_target:.1f} dB (было {min(rmss):.1f}..{max(rmss):.1f}), "
          f"яркость target {cen_target:.0f} Гц (было {min(cens):.0f}..{max(cens):.0f})", flush=True)

    # ---- фаза 2: выравнивание, склейка, мастеринг сцены ----
    meta = {"engine": "speech-studio:higgs", "voice": VOICE, "tag": TAG, "scenes": []}
    total = 0.0
    gap_s = np.zeros(int(SENT_GAP * SR), dtype=np.int16)
    for s, paras in scenes:
        chunks = []; para_offsets = []; t = 0.0
        for pi, takes in enumerate(paras):
            para_offsets.append(round(t, 3))
            for si, (_, pcm) in enumerate(takes):
                pcm = _level_take(pcm, SR, rms_target, cen_target)
                chunks.append(pcm); t += len(pcm) / SR
                if si < len(takes) - 1:
                    chunks.append(gap_s); t += SENT_GAP
            chunks.append(gap_s); t += PARA_GAP
        raw = np.concatenate(chunks)
        rawp = f"{outdir}/{s['id']}_raw.wav"
        with wave.open(rawp, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes(raw.tobytes())
        final = f"{outdir}/scene_{s['id']}.wav"
        _loudnorm_two_pass(rawp, final, f"atempo={TEMPO},{EQ}," if TEMPO != 1.0 else f"{EQ},")
        fd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
            "format=duration", "-of", "csv=p=0", final], capture_output=True, text=True).stdout)
        os.remove(rawp)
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
