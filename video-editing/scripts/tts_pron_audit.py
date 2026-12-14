#!/usr/bin/env python3
"""Аудит произношения: синтез -> ASR -> сверка с ожидаемым текстом.

Ищет:
 1) латинские аббревиатуры, оставшиеся в тексте для синтеза (higgs читает их
    русскими названиями букв: «Э-Т-Л» вместо «и-ти-эл»);
 2) фразы, где ASR-транскрипт сильно расходится с ожидаемым (ratio/cov);
 3) в транскрипте — русские названия букв («э т л», «а п и», «эл тэ»).
Запуск: ENGINE=higgs KEY_VER=4 TAG=anchor [только отчёт, ничего не меняет].
"""
import hashlib, json, os, re, subprocess, sys, wave, difflib
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location("fnv", os.path.join(os.path.dirname(os.path.abspath(__file__)), "full_narration_voice.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

C = m.C
script = json.load(open(f"{C}/script.json", encoding="utf-8"))
sents = []
for sc in script["scenes"]:
    for p in sc["paras"]:
        sents += [x for x in re.split(r"(?<=[.!?…])\s+", p.strip()) if x]
uniq = list(dict.fromkeys(sents))

LAT_ABBR = re.compile(r"(?<![A-Za-z])[A-Z]{2,}(?![A-Za-z])")
RUS_LETTERS = re.compile(r"\b(?:э\s+т\s+л|э\s+л\s+т|а\s+п\s+и|эл\s*т[эи]?|а[\s-]*пи)\b", re.I)

def key_of(s):
    sp = m.spoken(s)
    if m.ENGINE == "higgs":
        return sp, hashlib.md5(f"anchor|{m.HIGGS_ANCHOR}|{m.HIGGS_SEED}|{m.HIGGS_TEMP}|{sp}".encode()).hexdigest()[:12]
    return sp, hashlib.md5(f"lib|{m.VOICE}|{sp}".encode()).hexdigest()[:12]

def asr(pcm):
    with wave.open("/tmp/_pa.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(m.SR); w.writeframes(pcm.astype(np.int16).tobytes())
    subprocess.run(["ffmpeg","-v","error","-i","/tmp/_pa.wav","-ar","16000","-ac","1","/tmp/_pa16.wav","-y"], check=True)
    r = subprocess.run(["curl","-s","-m","60","-X","POST",f"{m.ASR_BASE}/v1/audio/transcriptions",
                        "-F","file=@/tmp/_pa16.wav","-F","model=parakeet-v3"], capture_output=True, text=True)
    try: return json.loads(r.stdout)["text"]
    except Exception: return ""

issues = []
for s in uniq:
    sp, key = key_of(s)
    f = f"{C}/tts/sent_{m.TAG}_{key}.wav"
    if not os.path.exists(f):
        issues.append(("MISSING", s)); continue
    # 1) аббревиатуры латиницей в тексте синтеза
    abbr = LAT_ABBR.findall(sp)
    with wave.open(f) as w:
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    got = asr(pcm)
    ratio, cov = m.asr_ratio(pcm, sp)
    flags = []
    if abbr: flags.append(f"LAT_ABBR {abbr}")
    if ratio < 0.8 or cov < 0.8: flags.append(f"r{ratio:.2f} c{cov:.2f}")
    if RUS_LETTERS.search(got): flags.append("RUS_LETTERS")
    if flags:
        issues.append(("; ".join(flags), s, got))
print(f"ПРОВЕРЕНО: {len(uniq)} фраз, замечаний: {len(issues)}")
for it in issues:
    print(" -", it[0], "|", it[1][:70])
    if len(it) > 2: print("      ASR:", it[2][:90])
