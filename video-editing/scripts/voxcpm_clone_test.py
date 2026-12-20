"""VoxCPM2 zero-shot clone test: тот же референс (higgs_lecteur), что и у higgs-прогона.

Запуск: HIP_VISIBLE_DEVICES=0 LD_PRELOAD=/opt/rocm/lib/libamdhip64.so.7 python voxcpm_clone_test.py
"""
import os, time, wave
os.environ.setdefault("HIP_VISIBLE_DEVICES", "0")
import torch
import soundfile as sf
from voxcpm import VoxCPM

MODEL = "/media/timoti/Storage/Work/vidproj/models/hf_cache/hub/models--openbmb--VoxCPM2/snapshots/7936080b41163874f38610f46f438e2c0757f9fd"
REF = "/home/timoti/.local/share/speech-studio/voices/higgs_lecteur.wav"
OUT = "/media/timoti/Storage/Work/vidproj/episodes/01-etl/work/condensed/tts/voxcpm_test"
os.makedirs(OUT, exist_ok=True)

SENTS = [
    "Приветствую вас. Первый выпуск цикла: что такое ETL и зачем дата-инженеру пайплайны.",
    "Скрейпинг — самый хрупкий этап: сайт может изменить вёрстку, и пайплайн встанет.",
    "Полная загрузка — это снимок состояния; инкрементальная — это постоянное движение.",
    "Данные превращаются в ценность, когда проходят путь от хаоса к структуре, "
    "от структуры — к витринам, а витрины — к решениям.",
]

t0 = time.time()
model = VoxCPM.from_pretrained(MODEL, load_denoiser=False)
print(f"load: {time.time()-t0:.0f}s", flush=True)

sr = model.tts_model.sample_rate
for i, s in enumerate(SENTS):
    t1 = time.time()
    wav = model.generate(text=s, reference_wav_path=REF, cfg_value=2.0,
                         inference_timesteps=10)
    dt = time.time() - t1
    arr = wav if hasattr(wav, "__len__") else wav
    import numpy as np
    arr = np.asarray(arr, dtype=np.float32)
    if arr.ndim > 1:
        arr = arr[0]
    out = f"{OUT}/voxcpm_clone_{i}.wav"
    sf.write(out, arr, sr)
    dur = len(arr) / sr
    print(f"{i}: audio {dur:.1f}s, gen {dt:.1f}s, RTF {dt/dur:.2f} -> {out}", flush=True)
print("DONE", flush=True)
