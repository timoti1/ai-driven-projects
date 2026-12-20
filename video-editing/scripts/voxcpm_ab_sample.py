"""A/B sample: те же фразы, что в higgs-кэше, синтезированные VoxCPM2 с тем же референсом."""
import os, time, json
os.environ.setdefault("HIP_VISIBLE_DEVICES", "0")
import soundfile as sf
import numpy as np
from voxcpm import VoxCPM

MODEL = "/media/timoti/Storage/Work/vidproj/models/hf_cache/hub/models--openbmb--VoxCPM2/snapshots/7936080b41163874f38610f46f438e2c0757f9fd"
REF = "/home/timoti/.local/share/speech-studio/voices/higgs_lecteur.wav"
OUT = "/media/timoti/Storage/Work/vidproj/episodes/01-etl/work/condensed/tts/voxcpm_test"
os.makedirs(OUT, exist_ok=True)

sents = json.load(open('/tmp/ab_sents.json'))
model = VoxCPM.from_pretrained(MODEL, load_denoiser=False)
sr = model.tts_model.sample_rate
chunks = []
for i, s in enumerate(sents):
    t1 = time.time()
    wav = model.generate(text=s, reference_wav_path=REF, cfg_value=2.0,
                         inference_timesteps=10)
    arr = np.asarray(wav, dtype=np.float32)
    if arr.ndim > 1:
        arr = arr[0]
    dt = time.time() - t1
    dur = len(arr) / sr
    print(f"{i}: audio {dur:.1f}s gen {dt:.1f}s RTF {dt/dur:.2f}", flush=True)
    chunks.append(arr)
    # пауза 0.45с между фразами
    chunks.append(np.zeros(int(0.45 * sr), dtype=np.float32))
full = np.concatenate(chunks)
sf.write(f"{OUT}/sample_voxcpm2_clone.wav", full, sr)
print(f"DONE total {len(full)/sr:.1f}s -> {OUT}/sample_voxcpm2_clone.wav", flush=True)
