# Valinor engine: multi-model migration and tuning, 2027-01-01

Measured 2027-01-01 on ryzen5800 (Gigabyte RX 9070 XT in the PCIe x16 slot,
Sapphire RX 9070 in the chipset x2 slot, Ryzen 7 5800, 94 GiB RAM). This is the
second Valinor optimization wave: after the NemoChonk migration documented in
[MISTRAL5_NANO_95B_VALINOR_2027-01-01.md](MISTRAL5_NANO_95B_VALINOR_2027-01-01.md)
and the first Valinor adoption in
[VALINOR_MIGRATION_2026-12-30.md](VALINOR_MIGRATION_2026-12-30.md), the
remaining llama-swap model families were swept and the winning entries moved to
Valinor. Companion tooling: [`../perf-bench`](../perf-bench).

## Key takeaways

- **Eight more llama-swap entries were moved to Valinor (or retuned on
  Valinor)**: both Muse-Glimmer IQ3_XXS twins, Swift15 Qwen3.8 IQ3_S, Avalon
  Qwen3.8 IQ3KS, Avalon Qwen4 IQ4K, dealignai Qwen4 Q4_K_M, and the SC117
  Qwen4 UD-Q4_K_XL profile (both the Valinor twin and the default
  `qwen4-35b-a3b` id).
- **Generation speed improved by 6% to 56% where Valinor is strong**, and
  prefill improved by 5% to 85% on the large MoE models. The biggest decode
  jumps were Muse-Glimmer IQ3_XXS (+55.5%) and Swift15 Qwen3.8 (+39.3%).
- **Valinor's native DFlash2 drafter became the main Qwen4 decoder**: on SC117
  Qwen4 UD-Q4_K_XL, DFlash2 pushed decode from 129.7 tok/s (previous embedded
  MTP record) to 160.3 tok/s with 5889.9 tok/s prefill. DFlash2 also beat MTP
  on dealignai Qwen4 (138.7 vs 127.0 tok/s) and on Qwen3.8 IQ3KS (79.5 vs
  72.5 tok/s), while MTP remained slightly better on Avalon Qwen4 IQ4K.
- **The old default `qwen4-35b-a3b` profile was replaced with the faster and
  higher-quant SC117 UD-Q4_K_XL profile** plus DFlash2: 5889.9 prefill /
  160.3 decode standalone, and 160.05 decode through llama-swap, versus the
  previous Strata 0.1.94 + Abiray IQ3_XXS baseline of 3926.8 prefill /
  151.05 decode.
- **Not every model should move**: Valinor's Autopilot covers five architecture
  families; dense models on Valinor's standard llama.cpp path were much slower
  than the existing `rdna-boosts r684` engine (Qwen3.8-27B: 48.84 vs 92.98
  tok/s decode), so dense Qwen3.8/DaisyRose models stayed on `rdna-boosts`.
  Hy4-Flash, dual-session/dual-GPU entries, CPU-only models and TTS models were
  deliberately left unchanged (details in §7).

## 1. Result table

All numbers below are `perf-bench` `engine-update` results: ~4000-token prompt,
512 generated tokens, 2 reps, cold prefill (front cache-busting nonce), warm
decode, server-side timings. Baselines were measured through llama-swap on port
8080 immediately before each candidate; candidates were measured standalone on
Valinor on port 5812, same GPU (Gigabyte RX 9070 XT). Prompt token counts differ
between tokenizers/harnesses (noted in §2), so rates are reported with prompt
lengths where useful; the same model/weights were used on both sides of every
A/B.

| Model entry | Baseline engine | Baseline prefill / decode (tok/s) | Valinor prefill / decode (tok/s) | Delta |
|---|---|---:|---:|---|
| `muse-glimmer-1.5-30b-iq3xxs-rdna` (+ Sapphire twin) | rdna-boosts r684 | 1312.7 / 63.45 | **1386.6 / 98.66** | +5.6% prefill, **+55.5% decode** |
| `qwen3.8-flash-swift15-abl-iq3_s` | Strata 0.1.94 | 1513.6 / 60.95 | **2584.1 / 84.91** | **+70.7% prefill, +39.3% decode** |
| `avalon-qwen3.8-flash-next` (IQ3KS) | Avalon 1f5093d | 1619.0 / 75.33 | **2752.4 / 79.53** | **+70% prefill, +5.6% decode** |
| `avalon-qwen4-35b-a3b-avalon-iq4k` | Avalon 1f5093d | 3018.8 / 148.15 | 5578.2 / 144.28 | **+84.8% prefill**, −2.6% decode |
| `qwen4-35b-a3b-dealignai-q4km-avalon` | Avalon 1f5093d | 2907.8 / 114.91 | **4676.8 / 138.68** | **+60.8% prefill, +20.7% decode** |
| `qwen4-35b-a3b-sc117-ud-q4kx-valinor` | Valinor + embedded MTP | 3.4–3.9k / 129.7 | **5889.9 / 160.3** | **DFlash2 Q8 adopted** (decode +23.6% over old MTP record) |
| `qwen4-35b-a3b` (default) | Strata 0.1.94 + Abiray IQ3_XXS | 3926.8 / 151.05 | **5889.9 / 160.3** (prod 160.05) | **+50.0% prefill, +6.1% decode**, higher quant |

The already-migrated Valinor entries from the previous waves remain in place
and are measured in their own documents:

| Existing Valinor entry | Previous baseline | Valinor result | Reference |
|---|---:|---:|---|
| `mistral5-nano-95b-a7b-compact` (NemoChonk IQ3_XXS + MTP) | 2243 / 79.8 | 2674–3044 / 106.0 | [MISTRAL5_NANO_95B_VALINOR_2027-01-01.md](MISTRAL5_NANO_95B_VALINOR_2027-01-01.md) |
| `qwen3.8-flash-next-abl-iq3xxs-valinor` (IQ3_XXS + DFlash2) | 1556.8 / 73.85 | 2458.5 / 109.88 | [VALINOR_MIGRATION_2026-12-30.md](VALINOR_MIGRATION_2026-12-30.md) |
| `muse-glimmer-1.5-30b-unc-iq3s-valinor` (IQ3_S + DFlash2) | 1376.7 / 60.03 | 1261.5 / 92.40 | [VALINOR_MIGRATION_2026-12-30.md](VALINOR_MIGRATION_2026-12-30.md) |

## 2. How the measurements were done

- **Baseline**: query the current production entry through llama-swap at
  `http://192.168.1.104:8080` using the same model ID that clients use.
  Baseline runs include all production flags, KV settings, and the old engine's
  drafter.
- **Candidate**: stop/unload the production process, launch Valinor directly on
  `127.0.0.1:5812` with `--valinor-auto on` and the same weights/drafter, then
  run the same `perf-bench` test on that port.
- **Protocol**: `tests/engine-update.json` — cold prefill with front nonce,
  512 generated tokens, 2 reps, warm decode. The harness uses llama.cpp server
  `timings` (`prompt_per_second`, `predicted_per_second`, cache counters).
  Valinor runs were tokenized by Valinor `/tokenize` (~5742–5760 prompt tokens
  for the 4k target); through llama-swap the harness fell back to heuristic
  calibration (~3992–4009 tokens). That is why prompt lengths in the table
  differ slightly; token rates are per actual prompt token and decode rates are
  independent of prompt length. For a production check, re-run through
  llama-swap (`qwen4-35b-a3b` gave 160.05 tok/s decode, matching 160.3
  standalone).
- **Quality rule**: no candidate used a lower quant than the entry it
  replaced. Muse, Swift15, Avalon Qwen3.8 IQ3KS, Avalon Qwen4 IQ4K and
  dealignai Qwen4 Q4_K_M reused the existing weights unchanged. The default
  `qwen4-35b-a3b` entry moved from the 3-bit Abiray IQ3_XXS Strata pack to the
  higher-quant 4-bit SC117 UD-Q4_K_XL GGUF, so quality is not reduced.
- **Validation**: all changed entries were smoke-tested through llama-swap
  after the restart (chat completion OK). The Sapphire Muse twin had one
  transient failed load while the card still had leftover VRAM from a previous
  process; a retry loaded in 26.7 s and returned HTTP 200.

## 3. Why Valinor is fast on this hardware

Valinor is not just another llama.cpp wrapper for this workload. The measured
gains come from four layers working together:

1. **RDNA4-specific kernels and execution paths.** The RX 9070 XT is
   `gfx1201` (RDNA4, 28 SMs). Valinor ships RDNA4 paths for WMMA / LDS, fast
   Wave32 routing, fused GDP decode (NemoChonk), fused three-stream residual
   read/norm/write (`WRES`), fused MoE merge/reduce, and graph capture for
   decode batches. On the Qwen4 / Qwen3.8 MoE models this turns both the
   prefill matrix kernels and the small per-token decode graph into much
   cheaper work than the older generic builds.
2. **Autopilot's VRAM/RAM co-design for large MoE models.** The card has only
   16 GB VRAM, but the host has 94 GiB RAM. Valinor's Autopilot detects the
   model architecture, expert count, dense weights, draft model and available
   RAM before ROCm initializes, then selects a single-GPU `PIN_ALL` plan (hot
   expert pool plus host-resident experts), `cache_ram`, `ctx-checkpoints`,
   `ubatch_fit-nkv`, prefill ring/prefetch split, and reserve/spare budgets.
   In the Qwen4 IQ4K run this kept 5805 resident experts with ~97% hit; in
   Qwen4/Qwen3.8 runs it allowed 200k context without losing the expert cache
   or crashing on prefill. This is why the MoE prefill numbers jumped from
   ~1.6–3.0k tok/s to ~4.7–5.9k tok/s.
3. **Native GPU speculative decoding (DFlash2 / DFlash / MTP).** The decode
   speedup is largely speculative decoding done on the GPU without a separate
   CPU draft loop. Valinor's native DFlash2 engine takes a standard DFlash2
   GGUF, uses target hidden-state taps from the specified layers, runs the
   draft tree/chain and verification on the same GPU, and adapts draft length
   by confidence. DFlash2 was the decisive win on Qwen4 SC117 (129.7 -> 160.3
   tok/s), dealignai Qwen4 (127.0 -> 138.7) and Qwen3.8 IQ3KS (72.5 -> 79.5).
   MTP remains available and won on Qwen4 Avalon IQ4K, where its 3-token draft
   had slightly better acceptance/overhead balance than DFlash2 on that
   specific head. NemoChonk uses the official MXFP4 MTP head with adaptive
   n-max 2 at 46–53% acceptance.
4. **Large-ubatch prefill and expert streaming.** Valinor's `ubatch-fit-nkv`
   and NemoChonk/Qwen4 prefill hoists move router/latent work ahead of the
   mixer, overlap host-to-GPU expert transfers, and size prefill chunks by
   live context occupancy. Raising `-b/-ub` to 16384 on NemoChonk took prefill
   from 1707 to 3044 tok/s; on Qwen4 the combination reached 4.7–5.9k tok/s.
   The `GGML_CUDA_MOE_CACHE_RESERVE_MB` / `OOM_SPARE_MB` and arena settings
   were left at Autopilot defaults except where explicitly tested (Qwen4
   SC117 uses `GGML_CUDA_MOE_ARENA_MB=0`, reserve 256, spare 128).

The same architecture also explains the limits: Valinor's Autopilot special
paths target specific GGUF architecture families (`qwen4exp`, `nemochonk`,
`muse-glimmer`, `nemotron_h_moe`, `hy_v4_flash`). A dense 27B Qwen3.8 file on
Valinor took the generic llama.cpp dense path and lost to the custom
`rdna-boosts r684` fork (48.84 vs 92.98 tok/s decode), so moving dense models
would have been a regression; we retained the existing engine for them.

## 4. Per-model settings and tuning notes

All entries below are in `/home/timoti/llama-swap/config.yml`. Every Valinor
entry uses these library/device environment variables; only the GPU index
changes between Gigabyte (`1`) and Sapphire (`0`):

```yaml
    env:
    - CUDA_VISIBLE_DEVICES=
    - HIP_VISIBLE_DEVICES=1
    - LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib
```

### 4.1 Muse-Glimmer 1.5 30B IQ3_XXS — Gigabyte

```yaml
  muse-glimmer-1.5-30b-iq3xxs-rdna:
    name: muse-glimmer-1.5-30b-iq3xxs-rdna
    capabilities:
      context: 150000
      tools: true
    cmd: >-
      /media/timoti/Data/repos/Valinor/llama-server
      --valinor-auto on
      -m /media/timoti/Storage/lmstudio/models/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-IQ3_XXS.gguf
      -md /media/timoti/Storage/lmstudio/models/Muse-Glimmer-1.5-30B/dflash-Muse-Glimmer-1.5-30B-Q4_0.gguf
      --spec-type draft-dflash
      -c 150000
      --reasoning-effort low
      --no-reasoning-preserve
      --host 0.0.0.0
      --port ${PORT}
      --metrics
    env:
    - CUDA_VISIBLE_DEVICES=
    - HIP_VISIBLE_DEVICES=1
    - LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib
    ttl: 1800
```

Same weights and same dflash Q4_0 drafter as the old rdna-boosts entry, so no
quality change. Result: prefill 1312.7 -> 1386.6 tok/s, decode 63.45 -> 98.66
tok/s (+55.5%), draft acceptance 0.177 with draft/out 4.08 (the native tree
drafter proposes much more than the old n-max 4 chain and still wins on
throughput).

### 4.2 Muse-Glimmer 1.5 30B IQ3_XXS — Sapphire

```yaml
  muse-glimmer-1.5-30b-iq3xxs-Sapphire-rdna:
    name: muse-glimmer-1.5-30b-iq3xxs-Sapphire-rdna
    capabilities:
      context: 150000
      tools: true
    cmd: >-
      /media/timoti/Data/repos/Valinor/llama-server
      --valinor-auto on
      -m /media/timoti/Storage/lmstudio/models/Muse-Glimmer-1.5-30B/Muse-Glimmer-1.5-30B-IQ3_XXS.gguf
      -md /media/timoti/Storage/lmstudio/models/Muse-Glimmer-1.5-30B/dflash-Muse-Glimmer-1.5-30B-Q4_0.gguf
      --spec-type draft-dflash
      -c 150000
      --reasoning-effort low
      --no-reasoning-preserve
      --host 0.0.0.0
      --port ${PORT}
      --metrics
    env:
    - CUDA_VISIBLE_DEVICES=
    - HIP_VISIBLE_DEVICES=0
    - LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib
    ttl: 1800
```

Same Valinor profile as the Gigabyte twin on the Sapphire RX 9070 (HIP0,
PCIe x2). Smoke-tested successfully on the Sapphire card; the Gigabyte A/B is
the reference for the engine gain.

### 4.3 Qwen3.8-Flash-Next Swift15 abliterated IQ3_S

```yaml
  qwen3.8-flash-swift15-abl-iq3_s:
    name: qwen3.8-flash-swift15-abl-iq3_s
    capabilities:
      context: 150000
      tools: true
    cmd: >-
      /media/timoti/Data/repos/Valinor/llama-server
      --valinor-auto on
      -m /media/timoti/Storage/lmstudio/models/SC117/Swift-1.5-abliterated-IQ3_S/Swift-Qwen3.8-Flash-Next-GSQ-RCO-abliterated-IQ3_S-00001-of-00002.gguf
      -md /media/timoti/Storage/lmstudio/models/valinor/Qwen3.8-Flash-Next-DFlash2-Q8_0.gguf
      --spec-type draft-dflash
      -c 150000
      --reasoning-effort low
      --reasoning-budget 4092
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

Same Swift15 weights as the old Strata entry; only the engine/drafter changed.
Result: 1513.6 -> 2584.1 tok/s prefill (+70.7%), 60.95 -> 84.91 tok/s decode
(+39.3%).

### 4.4 Qwen3.8-Flash-Next Avalon IQ3KS

```yaml
  avalon-qwen3.8-flash-next:
    name: avalon-qwen3.8-flash-next
    capabilities:
      context: 200000
      tools: true
    cmd: >-
      /media/timoti/Data/repos/Valinor/llama-server
      --valinor-auto on
      -m /media/timoti/Storage/lmstudio/models/freriadoc/Qwen3.8-Flash-Next-Avalon-GGUF/Qwen3.8-Flash-Next-Avalon-IQ3KS-00001-of-00033.gguf
      -md /media/timoti/Storage/lmstudio/models/valinor/Qwen3.8-Flash-Next-DFlash2-Q8_0.gguf
      --spec-type draft-dflash
      -c 200000
      --reasoning-effort low
      --reasoning-budget 4092
      --no-reasoning-preserve
      --host 0.0.0.0
      --port ${PORT}
      --metrics
    env:
    - CUDA_VISIBLE_DEVICES=
    - HIP_VISIBLE_DEVICES=1
    - LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib
    ttl: 86400
```

Valinor detected `arch=qwen4exp`, 47.4 GiB experts + 35.7 GiB PLE, kept PLE on
disk, `host=PIN_ALL`, 8192 batch, 200k context. MTP draft gave 3072 prefill /
72.53 decode; DFlash2 gave 2752 / 79.53, so DFlash2 was selected for generation
speed. Baseline Avalon 1f5093d was 1619.0 / 75.33; Valinor + DFlash2 is +70%
prefill and +5.6% decode.

### 4.5 Qwen4-35B-A3B Avalon IQ4K

```yaml
  avalon-qwen4-35b-a3b-avalon-iq4k:
    name: avalon-qwen4-35b-a3b-avalon-iq4k
    capabilities:
      context: 200000
      tools: true
    cmd: >-
      /media/timoti/Data/repos/Valinor/llama-server
      --valinor-auto on
      -m /media/timoti/Storage/lmstudio/models/freriadoc/Qwen4-35B-A3B-Avalon-GGUF/Qwen4-35B-A3B-Avalon-IQ4K-00001-of-00003.gguf
      -md /media/timoti/Storage/lmstudio/models/freriadoc/Qwen4-35B-A3B-Avalon-GGUF/MTP/mtp-Qwen4-35B-A3B-shared-Q8_0.gguf
      --spec-type draft-mtp
      --spec-draft-n-max 3
      -c 200000
      --reasoning-effort low
      --no-reasoning-preserve
      --host 0.0.0.0
      --port ${PORT}
      --metrics
    env:
    - CUDA_VISIBLE_DEVICES=
    - HIP_VISIBLE_DEVICES=1
    - LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib
    ttl: 1800
```

Tuning notes: Valinor Autopilot chose `host=PIN_ALL`, 8192 batch, 19.1 GiB
experts all resident in VRAM, 14.3 GiB PLE in RAM. MTP n-max 3 gave 5578.2
prefill / 144.28 decode; DFlash2 Q8 gave 5553.7 / 135.19; MTP n-max 4 gave
5542.3 / 126.84; `LLAMA_MTP_WINDOW=4096` reduced draft/out and dropped decode
to 128.54. The existing Avalon baseline was 3018.8 / 148.15, so Valinor trades
–2.6% decode for **+84.8% prefill** on this entry; MTP n3 is the selected
setting.

### 4.6 Qwen4-35B-A3B dealignai UNCENSORED Q4_K_M

```yaml
  qwen4-35b-a3b-dealignai-q4km-avalon:
    name: qwen4-35b-a3b-dealignai-q4km-avalon
    capabilities:
      context: 131072
      tools: true
    cmd: >-
      /media/timoti/Data/repos/Valinor/llama-server
      --valinor-auto on
      -m /media/timoti/Data/models/dealignai/Qwen4-35B-A3B-UNCENSORED-GGUF/Qwen4-35B-A3B-Q4_K_M.gguf
      -md /media/timoti/Data/models/dealignai/Qwen4-35B-A3B-UNCENSORED-GGUF/dflash2/Qwen4-35B-A3B-Dflash2-Q8_0.gguf
      --spec-type draft-dflash
      -c 131072
      --reasoning-effort low
      --no-reasoning-preserve
      --host 0.0.0.0
      --port ${PORT}
      --metrics
    env:
    - CUDA_VISIBLE_DEVICES=
    - HIP_VISIBLE_DEVICES=1
    - LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib
    ttl: 1800
```

Same Q4_K_M weights as the old Avalon entry (previously `--cpu-moe
--moe-cache auto` with lazy mmap). MTP n-max 3 on Valinor measured 5234.9
prefill / 127.04 decode; DFlash2 Q8 measured 4676.8 / **138.68** decode. DFlash2
was chosen for generation speed (+20.7% over Avalon 114.91 decode, +60.8%
prefill over 2907.8).

### 4.7 Qwen4-35B-A3B SC117 UD-Q4_K_XL Valinor entry

```yaml
  qwen4-35b-a3b-sc117-ud-q4kx-valinor:
    name: qwen4-35b-a3b-sc117-ud-q4kx-valinor
    capabilities:
      context: 200000
      tools: true
    cmd: >-
      /media/timoti/Data/repos/Valinor/llama-server
      --valinor-auto on
      -m /media/timoti/Storage/lmstudio/models/SC117/Qwen4-35B-A3B-abliterated-UD-Q4_K_XL/Qwen4-35B-A3B-abliterated-UD-Q4_K_XL-00001-of-00002.gguf
      -md /media/timoti/Data/models/dealignai/Qwen4-35B-A3B-UNCENSORED-GGUF/dflash2/Qwen4-35B-A3B-Dflash2-Q8_0.gguf
      --spec-type draft-dflash
      -c 200000
      --reasoning-effort low
      --reasoning-budget 6000
      --no-reasoning-preserve
      --host 0.0.0.0
      --port ${PORT}
      --metrics
    env:
    - CUDA_VISIBLE_DEVICES=
    - HIP_VISIBLE_DEVICES=1
    - LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib
    - GGML_CUDA_MOE_ARENA_MB=0
    - GGML_CUDA_MOE_CACHE_RESERVE_MB=256
    - GGML_CUDA_OOM_SPARE_MB=128
    ttl: 3600
```

The SC117 UD-Q4_K_XL weights were already on disk; this entry previously used
the embedded MTP with `--spec-type draft-mtp --spec-draft-n-max 3` (129.7
decode record). Adding the TensorFold Qwen4 DFlash2 Q8_0 drafter and switching
to `--spec-type draft-dflash` gave 5889.9 prefill / **160.3 decode** (draft
acceptance 0.691, draft/out 0.884). The arena/reserve/spare values were kept
from the previously tuned Qwen4 Valinor profile and were the environment used
for this test.

### 4.8 Default `qwen4-35b-a3b` entry

```yaml
  qwen4-35b-a3b:
    name: qwen4-35b-a3b
    checkEndpoint: /props
    useModelName: qwen4ista
    capabilities:
      context: 200000
      tools: true
    cmd: >-
      /media/timoti/Data/repos/Valinor/llama-server
      --valinor-auto on
      -m /media/timoti/Storage/lmstudio/models/SC117/Qwen4-35B-A3B-abliterated-UD-Q4_K_XL/Qwen4-35B-A3B-abliterated-UD-Q4_K_XL-00001-of-00002.gguf
      -md /media/timoti/Data/models/dealignai/Qwen4-35B-A3B-UNCENSORED-GGUF/dflash2/Qwen4-35B-A3B-Dflash2-Q8_0.gguf
      --spec-type draft-dflash
      -c 200000
      --reasoning-effort low
      --reasoning-budget 6000
      --no-reasoning-preserve
      --host 0.0.0.0
      --port ${PORT}
      --metrics
    env:
    - CUDA_VISIBLE_DEVICES=
    - HIP_VISIBLE_DEVICES=1
    - LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib
    - GGML_CUDA_MOE_ARENA_MB=0
    - GGML_CUDA_MOE_CACHE_RESERVE_MB=256
    - GGML_CUDA_OOM_SPARE_MB=128
    ttl: 1800
```

The default model ID keeps its `checkEndpoint` and `useModelName` compatibility
fields. It now points to the higher-quant SC117 UD-Q4_K_XL weights (4-bit vs
the old Abiray IQ3_XXS Strata pack, 36.62 GB) and DFlash2 Q8 drafter. Result:
5889.9 prefill / 160.3 decode standalone, 160.05 decode through llama-swap,
versus the old Strata 0.1.94 + Abiray baseline 3926.8 / 151.05. Quality is not
lower; both weights are abliterated/uncensored Qwen4 builds and the new quant
is larger.

### 4.9 Existing Valinor entries retained unchanged

These were already migrated and keep their tuned settings:
`mistral5-nano-95b-a7b-compact`
(`NemoChonk-Nano-95B-A7B-Preview-GSQ-RCO-IQ3_XXS.gguf` + MXFP4 MTP head,
`-c 200000 -b 16384 -ub 16384`),
`qwen3.8-flash-next-abl-iq3xxs-valinor`
(`SC117-abl IQ3_XXS` + `Qwen3.8-Flash-Next-DFlash2-Q8_0.gguf`,
`GGML_CUDA_MOE_ARENA_MB=0`), and
`muse-glimmer-1.5-30b-unc-iq3s-valinor`
(`Muse-Glimmer-1.5-30B-Uncensored-IQ3_S.gguf` + local dflash Q4_0).
Their full commands and measured history are in the two linked documents at
the top of this file.

## 5. Engine selection summary

| Family / entry | Decision | Reason |
|---|---|---|
| Qwen4-35B-A3B (SC117, Abiray/old default, dealignai, Avalon IQ4K) | **Valinor** | Autopilot `qwen4exp` + native DFlash2/MTP; 4.7–5.9k prefill, decode up to 160.3 |
| Qwen3.8-Flash-Next (Swift15, Avalon IQ3KS, SC117 abliterated) | **Valinor** | Autopilot `qwen4exp`; DFlash2 gave +5.6–49% decode and +58–71% prefill |
| Muse-Glimmer IQ3_XXS / Uncensored IQ3_S | **Valinor** | Autopilot `muse-glimmer` + DFlash2 tree; +54–55% decode |
| NemoChonk / Mistral 5 Nano | **Valinor** | Autopilot `nemochonk` + MTP; +31–33% decode, +19–36% prefill |
| Dense Qwen3.8-27B / DaisyRose-27B | Keep `rdna-boosts r684` | Valinor standard llama.cpp path was 48.84 vs 92.98 tok/s decode on Qwen3.8-27B |
| Hy4-Flash SQ64 | Keep Strata | Only Strata-native pack exists on disk; no Valinor-compatible GGUF without downloading different/lower quant |
| Qwen3.8 dual-GPU Strata / Avalon C2 dual-session | Keep specialized | Multi-GPU / multi-slot production roles; not part of this single-slot swap |
| Nanbeige 3B, TutorRL-7B, SocraticLM-7B | Keep existing | Generic dense/small models; no Valinor Autopilot family, existing rdna-boosts/Vulkan profiles already tuned |
| CPU-only Qwen3.6 / Qwen4, TTS models | Keep existing | CPU or specialized audio/TTS server paths; Valinor Autopilot does not apply |

## 6. Production state and rollback

- Config: `/home/timoti/llama-swap/config.yml`
- Backup before this wave:
  `/home/timoti/llama-swap/config.yml.bak-valinor-wave2-20270101`
  (and the previous Mistral backup
  `/home/timoti/llama-swap/config.yml.bak-mistral-valinor-iq3-20270101`)
- Model count remains 30; Valinor now serves 11 of them.
- All changed model IDs and contexts are preserved; router aliases still match
  the existing matrix.
- Smoke tests completed for all changed entries:
  `muse-glimmer-1.5-30b-iq3xxs-rdna`,
  `muse-glimmer-1.5-30b-iq3xxs-Sapphire-rdna`,
  `qwen3.8-flash-swift15-abl-iq3_s`, `avalon-qwen3.8-flash-next`,
  `avalon-qwen4-35b-a3b-avalon-iq4k`,
  `qwen4-35b-a3b-dealignai-q4km-avalon`,
  `qwen4-35b-a3b-sc117-ud-q4kx-valinor`, and `qwen4-35b-a3b`.
- Rollback is a file restore plus llama-swap restart; all old Strata/Avalon
  profiles and model files remain on disk.

## 7. Benchmark tags

The measurements above are stored in `perf-bench/results/runs.csv` under these
tags:

- `muse-iq3xxs-baseline-rdna`, `muse-iq3xxs-valinor-auto-150k`
- `swift15-baseline-strata`, `swift15-valinor-dflash-auto-150k`
- `qwen38-flash-avalon-baseline`, `qwen38-flash-avalon-iq3ks-valinor-mtp`,
  `qwen38-flash-avalon-iq3ks-valinor-dflash`
- `qwen4-avalon-iq4k-baseline-avalon`, `qwen4-avalon-iq4k-valinor-mtp`,
  `qwen4-avalon-iq4k-valinor-dflash`, `qwen4-avalon-iq4k-valinor-mtp-n4`,
  `qwen4-avalon-iq4k-valinor-mtp-window`
- `qwen4-dealignai-baseline-avalon`, `qwen4-dealignai-valinor-mtp`,
  `qwen4-dealignai-valinor-dflash`
- `qwen4-sc117-valinor-dflash`
- `qwen4-35b-a3b-valinor-dflash-prod`

Re-run protocol example:

```bash
cd /mnt/d/lmstudio/ai-driven-projects/perf-bench
python3 bench.py --host 192.168.1.104 --port 8080 \
  --model qwen4-35b-a3b \
  --tests tests/engine-update.json \
  --tag qwen4-35b-a3b-next-check \
  --repeat 2 --timeout 900 --gpu off
```
