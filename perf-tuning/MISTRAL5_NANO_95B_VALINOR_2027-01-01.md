# Mistral 5 Nano 95B A7B: Valinor migration and tuning

Measured 2027-01-01 on ryzen5800 (Gigabyte RX 9070 XT in the PCIe x16 slot,
Sapphire RX 9070 in the chipset x2 slot, Ryzen 7 5800, 94 GiB RAM). Companion
tooling: [`../perf-bench`](../perf-bench). Related:
[VALINOR_MIGRATION_2026-12-30.md](VALINOR_MIGRATION_2026-12-30.md) (Valinor
adoption for Qwen4 / Qwen3.8 / Muse-Glimmer),
[ENGINE_UPDATE_2026-12-29.md](ENGINE_UPDATE_2026-12-29.md) (previous Math/HIP
engine update and rollback).

## Key takeaways

- **Mistral 5 Nano is now served by Valinor v1.1.10 with the
  Valinor-recommended `IQ3_XXS` quant + MTP drafter**. It beats the previous
  Strata 0.1.96 + DMTP5 production entry on both phases:
  - decode: **104.6 tok/s standalone / 106.0 tok/s through llama-swap** vs
    **79.8 tok/s** baseline (**+31% to +33%**);
  - prefill: **3044 tok/s standalone / 2674 tok/s through llama-swap** vs
    **2243 tok/s** baseline (**+19% to +36%**);
  - MTP acceptance: **~47–48%** fixed-prompt, **60.6%** over mixed production
    requests in the dashboard log.
- **The existing MXFP4 GGUF (51 GiB) is the wrong file for a 16 GB card.**
  Valinor ran it at only 68.4 tok/s with no drafter; the 51 GiB expert set did
  not fit comfortably into the 16 GB expert cache. The recommended
  `GSQ-RCO-IQ3_XXS` file is 34.47 GiB and raised warm decode to 88.4 tok/s
  before speculative decoding.
- **Batch/ubatch 16384 is the key prefill lever** on this model: 2048 -> 16384
  raised prefill from 1707 to 3044 tok/s with MTP, while decode stayed at
  104–106 tok/s.
- **MTP wins; the converted TensorFold DFlash2 Q8_0 drafter loses** on this
  16 GB card. DFlash2 measured 81.6 tok/s decode at batch 2048 and 77.7 at
  batch 16384 with MTP-like acceptance only ~0.36; MTP gives 104.6 tok/s at
  batch 16384.
- **Keep Valinor Autopilot's pinned host layout for NemoChonk.** Unlike Qwen4,
  `GGML_CUDA_MOE_ARENA_MB=0` regressed MXFP4 from 68.8 to 62.6 tok/s. The final
  entry uses Autopilot defaults (`host=PIN_ALL`, `PIN_ALL` margin 7168 MiB,
  reserve 1024 MiB, OOM spare 512 MiB at batch 16384).

## 1. Hardware and benchmark protocol

| Component | Value |
|---|---|
| Inference GPU | Gigabyte RX 9070 XT, HIP1, PCIe x16, gfx1201, 16 GB |
| Secondary GPU | Sapphire RX 9070, HIP0, PCIe x2 |
| CPU / RAM | Ryzen 7 5800; 94 GiB RAM (4 DIMMs: 2×16 + 2×32 GiB, DDR4-3600) |
| Valinor | `/media/timoti/Data/repos/Valinor`, v1.1.10 (`f5bd1a275`, llama.cpp 0.8.0-dev build 77) |
| Model | `NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ3_XXS` (ISTA-DASLab), 34.47 GiB |
| MTP drafter | `mtp-NemoChonk-Nano-95B-A7B-Preview-MXFP4.gguf` (ggml-org), 3.29 GiB |

Benchmark protocol: `perf-bench` `tests/engine-update.json` — cold prefill with
a front cache-busting nonce, 512 generated tokens, 2 reps, warm decode, median
reported. `perf-bench` uses server `timings` when available. Prompt lengths are
reported per run: standalone Valinor runs tokenized to ~5158 tokens with its
`/tokenize`; through llama-swap the harness used its heuristic calibration and
produced ~3591 tokens, matching the baseline run (~3589 tokens) so the
through-swap before/after comparison is apples-to-apples.

## 2. Baseline: Strata 0.1.96 + DMTP5

Before changing the engine, the production entry
`mistral5-nano-95b-a7b-compact` used Strata 0.2.44 with NemoChonk ncx 0.1.96,
the Compact `.strata` pack (38.15 GB), and `NemoChonk-Nano-95B-A7B-DMTP5.strata`
with `NCX_MTP_DEPTH=2`, `NCX_MTP_HOT_EXPERTS=192`, `NCX_SPEC_SAMPLED=1`, ctx
200000.

Measured through llama-swap on 2027-01-01:

| Metric | Value |
|---|---:|
| Prefill | 2243.2 tok/s (spread 0.2%) |
| Decode | 79.8 tok/s (spread 0.0%) |
| MTP acceptance | 0.5272 |
| Draft tokens / output | 0.663 |

The earlier 2026-12-30 baseline after DMTP5 enablement was 2259.3 prefill /
80.0 decode, consistent with this re-measurement.

## 3. Why the existing MXFP4 GGUF was replaced

The existing file was the official
`NemoChonk-Nano-95B-A7B-Preview-MXFP4_MOE` GGUF (53.4 GB, ~51 GiB, 44.6 GiB of
experts in Valinor's estimate). On a 16 GB card Valinor's expert cache was too
small for it (about 65% hit in the first run), and the extra 51 GiB of host
weights also cost RAM bandwidth.

Tests with Valinor v1.1.10, Autopilot, ctx 200000, Gigabyte GPU1:

| MXFP4 variant | Prefill tok/s | Decode tok/s | MTP/draft acc |
|---|---:|---:|---:|
| Autopilot, no drafter | 2171.7 | 68.44 | — |
| Autopilot + TensorFold DFlash2 Q8_0 | 1993.8 | 63.95 | 0.346 |
| Autopilot, `RESERVE=256`, `SPARE=128`, no drafter | 2172.5 | 68.75 | — |
| Autopilot + `GGML_CUDA_MOE_ARENA_MB=0`, no drafter | 2100.1 | 62.59 | — |

The DFlash2 conversion (TensorFold BF16 safetensors -> Q8_0 GGUF, 947 MiB) was
not useful on MXFP4: acceptance was ~0.35 and the validator overhead reduced
decode below plain decoding. Disabling the host arena also hurt NemoChonk.

## 4. Model selection: the Valinor-recommended IQ3_XXS

Valinor's README and hardware reports recommend `IQ3_XXS` (36.5 GiB class) over
`MXFP4_MOE` (51 GiB) for 16–20 GB cards with 64+ GB RAM; the docs call out
`ISTA-DASLab` GSQ-RCO IQ3_XXS specifically as a supported mixed-quant NemoChonk
file.

Selected file:

- Repo: `ISTA-DASLab/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-GGUF`
- File: `NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ3_XXS.gguf`
- Size: 37,009,231,456 bytes (**34.47 GiB**)
- SHA-256: `2cf406d8e2e4d1ac09012c77a5e47a0933ff91d2a80b174dffa053b067285276`
- Path: `/media/timoti/Storage/lmstudio/models/valinor/nemochonk-iq3xxs/`
- Drafter: `/media/timoti/Storage/lmstudio/models/valinor/mtp-NemoChonk-Nano-95B-A7B-Preview-MXFP4.gguf`
  (ggml-org, 3,530,486,464 bytes = 3.29 GiB)

Valinor Autopilot detects this model as `arch=nemochonk` with **30.4 GiB
experts + 3.9 GiB dense**, which fits `host=PIN_ALL` on the 94 GiB host. With
batch 16384 the cache reached **5176 resident experts (11.46 GiB)** and **~89–90%
hit** during the fixed-prompt run.

## 5. Engine and drafter sweep

All rows below use the same IQ3_XXS file, Valinor Autopilot, ctx 200000, q8_0
K / q4_0 V, Gigabyte RX 9070 XT. "MTP" is the ggml-org MXFP4 MTP head loaded with
`--spec-type draft-mtp`; "DFlash2" is the converted TensorFold Q8_0 drafter.

| Variant | Prefill tok/s | Decode tok/s | Draft acc | Notes |
|---|---:|---:|---:|---|
| Valinor IQ3, no drafter, batch 2048 | 1269.3 | 88.37 | — | Autopilot default batch |
| Valinor IQ3, no drafter, batch 8192 | 3409.2 | 85.53 | — | Prefill +169% |
| Valinor IQ3, no drafter, batch 16384 | 3379.2 | 86.37 | — | Best no-draft balance |
| Valinor IQ3, no drafter, batch 16384, reserve 256 / spare 128 | 3387.7 | 86.51 | — | Noise-level +0.2% |
| Valinor IQ3 + DFlash2 Q8, batch 2048 | 1564.4 | 81.64 | 0.356 | Worse than no-draft |
| Valinor IQ3 + DFlash2 Q8, batch 16384, `LLAMA_DFLASH_CONF=0` | 2879.6 | 77.70 | 0.374 | Still worse |
| Valinor IQ3 + MTP, batch 2048 | 1706.7 | 104.61 | 0.492 | Decode win, prefill low |
| Valinor IQ3 + MTP, batch 8192 | 3039.7 | 102.66 | 0.469 | Prefill recovered |
| **Valinor IQ3 + MTP, batch 16384** | **3043.8** | **104.58** | **0.481** | Chosen |
| **Production via llama-swap, MTP, batch 16384** | **2673.9** | **105.98** | **0.532** | Warm re-test; spread 3.8% / 2.0% |
| **Baseline Strata 0.1.96 + DMTP5** | 2243.2 | 79.80 | 0.527 | Previous production |

Production llama-swap first probe gave 2889.0 prefill / 103.69 decode with
higher spread (16.6% prefill from cold first rep); the warm repeat above is the
representative production result. Direct standalone runs reached 3043.8 prefill.

### Batch and MTP findings

- **Batch 2048 -> 8192/16384** is the largest prefill win: MTP prefill went
  1707 -> 3040/3044 tok/s. Batch 16384 costs ~5% resident expert cache
  (5176 vs 5294) but decode stayed within noise; use 16384 for much faster
  prompt ingestion.
- **MTP n-max 2 / n-min 1 adaptive** is Valinor Autopilot's NemoChonk default
  and delivered ~0.47–0.53 acceptance and ~104–106 tok/s. MTP added ~21% decode
  over the same-batch no-draft arm (86.4 -> 104.6 tok/s) while prefill gave up
  ~10% (3379 -> 3044 tok/s); the net result still beats baseline on both phases.
- **DFlash2** was tested and rejected. The drifter conversion reached 81.6/77.7
  tok/s decode with only ~0.36–0.37 acceptance on this prompt mix; MTP is the
  better drafter for this model on the RX 9070 XT.
- **Reserve/spare** were left at Autopilot defaults (`GGML_CUDA_MOE_CACHE_RESERVE_MB=1024`
  and `GGML_CUDA_OOM_SPARE_MB=512` at batch 16384). Manually lowering them to
  256/128 did not produce a meaningful gain at batch 16384 in the no-draft arm
  and reduces long-prefill headroom.

## 6. Final production settings

### llama-swap entry

Config: `/home/timoti/llama-swap/config.yml`, model id
`mistral5-nano-95b-a7b-compact` (router alias `mistral5` unchanged).

```yaml
  mistral5-nano-95b-a7b-compact:
    name: mistral5-nano-95b-a7b-compact
    capabilities:
      context: 200000
      tools: true
    cmd: >-
      /media/timoti/Data/repos/Valinor/llama-server
      --valinor-auto on
      -m /media/timoti/Storage/lmstudio/models/valinor/nemochonk-iq3xxs/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ3_XXS.gguf
      -md /media/timoti/Storage/lmstudio/models/valinor/mtp-NemoChonk-Nano-95B-A7B-Preview-MXFP4.gguf
      --spec-type draft-mtp
      -c 200000
      -b 16384
      -ub 16384
      --reasoning-effort low
      --no-reasoning-preserve
      --host 0.0.0.0
      --port ${PORT}
      --metrics
    env:
    - CUDA_VISIBLE_DEVICES=
    - HIP_VISIBLE_DEVICES=1
    - LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib
    ttl: 3600
```

The full description string in the live config also records the measured
before/after numbers and the rejected variants.

### Standalone equivalent

```bash
cd /media/timoti/Data/repos/Valinor
HIP_VISIBLE_DEVICES=1 CUDA_VISIBLE_DEVICES= \
LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib \
./llama-server --valinor-auto on \
  -m /media/timoti/Storage/lmstudio/models/valinor/nemochonk-iq3xxs/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ3_XXS.gguf \
  -md /media/timoti/Storage/lmstudio/models/valinor/mtp-NemoChonk-Nano-95B-A7B-Preview-MXFP4.gguf \
  --spec-type draft-mtp \
  -c 200000 -b 16384 -ub 16384 \
  --reasoning-effort low --no-reasoning-preserve \
  --host 0.0.0.0 --port 5808 --metrics
```

With `--valinor-auto on` the resolved settings were:

- planning: single GPU `ROCm0`, `host=PIN_ALL`, margin 7168 MiB, `cache_ram=20992 MiB`,
  `ctx=200000`, `batch=16384/16384`, reserve 1024 MiB, spare 512 MiB,
  `ubatch_fit=nkv`, auto `--cache-ram` 20992, 8 checkpoints, 2 park checkpoints;
- CLI defaults: `-ngl 99 -cmoe --ubatch-fit-nkv -fa on -ctk q8_0 -ctv q4_0 --jinja --parallel 1`;
- MTP defaults: `--spec-type draft-mtp --spec-draft-n-max 2 --spec-draft-n-min 1 --spec-draft-p-min 0`,
  `-ubd 256 -ctkd q8_0 -ctvd q8_0`, `LLAMA_MTP_WINDOW=4096`;
- Autopilot kernel env: `GGML_CUDA_RDNA_HEAD=1`, `LLAMA_TP_EXPERT_VRAM=0`,
  `GGML_CUDA_MOE_SHEXP_STREAM=0`, `GGML_CUDA_EMBED_MAPPED_HOST=1`,
  `GGML_CUDA_ROUTER_F16_PAIR=1`, `GGML_MOE_SPARSE_W2=1`,
  `GGML_CUDA_MOE_ROUTER_F32=1`, `GGML_CUDA_NEMOCHONK_PREFILL_RING=1`,
  `GGML_CUDA_MOE_RING_PROMOTE=1`, `GGML_CUDA_MOE_FUSE_MERGE_REDUCE=1`,
  `GGML_CUDA_MOE_PREFILL_CPU_SPLIT=1`, `LLAMA_NEMOCHONK_PREFILL_HOIST=1`,
  `GGML_CUDA_WRES_FUSE_WRITE_READ=1`, `GGML_CUDA_GDP_FUSED_DECODE=1`,
  `LLAMA_NEMOCHONK_GDP_REPLAY=1`, `GGML_CUDA_MOE_PREFILL_SCRATCH_BORROW=1`.

Note: `ulimit -l` on the host was 12,348,956 KiB and Valinor logged
`mlock of the experts refused`; performance was still as measured above. If
you want pinned host experts, raise the memlock limit in the service unit or
shell (`ulimit -l unlimited`) and re-test, especially before long-running
production use.

### Model download and verification

```bash
mkdir -p /media/timoti/Storage/lmstudio/models/valinor/nemochonk-iq3xxs
cd /media/timoti/Storage/lmstudio/models/valinor/nemochonk-iq3xxs
aria2c -c -x 8 -s 8 -k 1M --file-allocation=none \
  -o NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ3_XXS.gguf \
  "https://huggingface.co/ISTA-DASLab/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-GGUF/resolve/main/NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ3_XXS.gguf"
sha256sum NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ3_XXS.gguf
# expected: 2cf406d8e2e4d1ac09012c77a5e47a0933ff91d2a80b174dffa053b067285276

cd /media/timoti/Storage/lmstudio/models/valinor
aria2c -c -x 8 -s 8 -k 1M --file-allocation=none \
  -o mtp-NemoChonk-Nano-95B-A7B-Preview-MXFP4.gguf \
  "https://huggingface.co/ggml-org/NemoChonk-Nano-95B-A7B-Preview-GGUF/resolve/main/mtp-NemoChonk-Nano-95B-A7B-Preview-MXFP4.gguf"
```

### Benchmark command

```bash
cd /mnt/d/lmstudio/ai-driven-projects/perf-bench
python3 bench.py --host 192.168.1.104 --port 8080 \
  --model mistral5-nano-95b-a7b-compact \
  --tests tests/engine-update.json \
  --tag mistral5-valinor-iq3xxs-mtp-b16k-200k-prod-warm \
  --repeat 2 --timeout 900 --gpu off
```

## 7. Live metrics screenshots

Both screenshots were taken from the llama-metrics dashboard at
`http://192.168.1.104:8090/` on 2027-01-01 while the new production entry was
serving 1400-token streaming generations.

### Live tab: decode in progress

![llama-metrics Live tab while Mistral 5 Nano is decoding on Valinor, 2027-01-01](mistral-valinor-dashboard-live-2027-01-01.png)

The capture shows an active decode of 92.6 tok/s at the screenshot instant,
session mean 95.6 tok/s, p95 122.8 tok/s, peak 135.1 tok/s, and MTP acceptance
48.2% on the active GPU card. The recent-request table shows individual Mistral
requests at 97–138 tok/s decode, ~2.5–3k tok/s prefill, and 41–81% MTP
acceptance. GPU utilization is 98%, VRAM 15.5G/15.9G, power ~210 W.

### Statistics tab: one hour of Mistral production traffic

![llama-metrics Statistics tab for the last hour of Mistral 5 Nano traffic, 2027-01-01](mistral-valinor-dashboard-stats-2027-01-01.png)

With the 1-hour range selected, 26 requests are shown for
`mistral5-nano-95b-a7b-compact` only: averaged **105.4 tok/s decode**,
**2743 tok/s prefill**, **60.6% weighted MTP acceptance**, 199K tokens
processed, and 100% of the displayed model share. The by-model row confirms the
same model/GPU pair; the lower panels show per-request distribution (average
102.4 decode, median 104.1, p90 112.6) and decode speed over time.

## 8. Rollback and artifacts

- Backup of the previous Strata entry:
  `/home/timoti/llama-swap/config.yml.bak-mistral-valinor-iq3-20270101`
- Old Strata pack, JSON config and DMTP5 files remain on disk at
  `/media/timoti/Storage/lmstudio/models/strata-engine/NemoChonk-Nano-95B-A7B-Strata/`
  and `/media/timoti/Data/repos/Strata/`.
- Rejected artifacts kept for reference:
  - MXFP4 GGUF: `/media/timoti/Data/PolyStrata-data/models/nemochonk-mxfp4/`
  - Converted TensorFold DFlash2 Q8_0:
    `/media/timoti/Storage/lmstudio/models/valinor/NemoChonk-Nano-95B-A7B-DFlash2-Q8_0.gguf`
- Benchmarks are recorded in `perf-bench/results/runs.csv` under tags
  `mistral-baseline-strata-dmtp5`,
  `mistral-valinor-mxfp4-auto-200k-nodraft`,
  `mistral-valinor-mxfp4-auto-200k-dflashq8`,
  `mistral-valinor-iq3xxs-auto-200k-nodraft`,
  `mistral-valinor-iq3xxs-mtp-b16k-200k`, and
  `mistral5-valinor-iq3xxs-mtp-b16k-200k-prod-warm`.
