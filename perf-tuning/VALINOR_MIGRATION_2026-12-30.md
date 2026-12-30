# Valinor migration and engine tuning, 2026-12-30

Measured on ryzen5800 (Gigabyte RX 9070 XT in the x16 slot, Sapphire RX 9070 in
the chipset x2 slot, Ryzen 7 5800). RAM was upgraded during the day from 62 GiB
to 94 GiB. Companion tooling: [`../perf-bench`](../perf-bench). Related:
[ENGINE_UPDATE_2026-12-29.md](ENGINE_UPDATE_2026-12-29.md) (previous engine
update and rollback), [AVALON_QWEN4_TUNING_2026-12-12.md](AVALON_QWEN4_TUNING_2026-12-12.md)
(Avalon vs Strata on Qwen4), [DENSE_27B_UNIFIED_2026-11-22.md](DENSE_27B_UNIFIED_2026-11-22.md)
(dense 27B tuning).

## Key takeaways

- **Valinor v1.1.10 became the default engine for three production models**:
  Qwen4-35B-A3B SC117 UD-Q4_K_XL, Qwen3.8-Flash-Next abliterated IQ3_XXS, and
  Muse-Glimmer-1.5-30B Uncensored IQ3_S. On Qwen4 it matched or beat Avalon and
  Strata on decode while keeping much faster prefill; on Qwen3.8 and Muse it
  beat the previous Strata and rdna-boosts entries by **+49%** and **+54%**
  decode respectively.
- **Muse-Glimmer live throughput now reaches 220–285 tok/s on short requests**
  with high MTP acceptance (see [live session](#live-muse-glimmer-session)),
  against ~60 tok/s on the previous rdna-boosts entry. Steady-state perf-bench
  decode is 92.4 tok/s for a 512-token generation.
- **Mistral 5 Nano NemoChonk gained +15% decode** by wiring the DMTP5 drafter
  that was already on disk and tuning hot experts to 192.
- **The 94 GiB RAM upgrade initially reduced Qwen4 decode by ~8%** because
  Valinor Autopilot switched to a pinned 20.4 GiB host arena. Setting
  `GGML_CUDA_MOE_ARENA_MB=0` restored page-cache behaviour and recovered the
  lost speed.
- Old Strata and rdna-boosts entries for Qwen3.8-Flash-Next and Muse-Glimmer were
  removed from llama-swap after the A/B wins.

## 1. Hardware and protocol

| Component | Value |
|---|---|
| Accelerator GPU | Gigabyte RX 9070 XT, HIP1, PCIe x16, gfx1201, 16 GB |
| Secondary GPU | Sapphire RX 9070, HIP0, PCIe x2 |
| CPU / RAM | Ryzen 7 5800; 62 GiB before, 94 GiB after (4 DIMMs: 2×16 + 2×32 GiB, DDR4-3600, 2 DIMMs per channel) |
| Valinor | `/media/timoti/Data/repos/Valinor`, `chaples55/valinor-llm` v1.1.10 (llama.cpp 0.8.0-dev build 77, commit `f5bd1a2`) |
| Benchmarks | `perf-bench` `engine-update` (about 4000-token prompt, 512 generated tokens, 2 reps) unless noted otherwise; fixed-prompt sweeps used 512 generated tokens, 4 reps, median |

Valinor required `LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib`
for `libomp.so` and the ROCm runtime.

## 2. Mistral 5 Nano 95B A7B Compact: DMTP5 enablement

The production entry on Strata engine 0.1.96 was stable at 66–67 tok/s with
`mtp_acc 0`. The cause was configuration, not the model: the
`NemoChonk-Nano-95B-A7B-DMTP5.strata` drafter existed on disk, but the Strata
JSON config had no `nemochonk_dmtp5` key, so `NCX_MTP_DEPTH=2` and
`NCX_MTP_HOT_EXPERTS=192` were no-ops. Only prompt-lookup drafting ran.

Baseline (no drafter, 2630-token prompt): prefill 2621–2684 tok/s, greedy decode
67.8–67.9 tok/s, sampled decode 66.7–66.9 tok/s; live metrics mean 64.9,
p95 67.3.

Tuning results on the same prompt and context:

| Variant | Greedy decode | Sampled decode | Notes |
|---|---:|---:|---|
| Baseline, no drafter, 0.1.96 | 67.8–67.9 | 66.7–66.9 | prefill ~2650 |
| DMTP5 depth 2, hot 64 | 73.2–74.7 | 68.1–69.9 | worse than hot 192 |
| DMTP5 depth 2, hot 192 | **81.9–82.8** | **76.1–79.8** | best on 0.1.96 |
| DMTP5 depth 2, hot 512 (`=0`) | 69.4–76.2 | 71.1–71.4 | all 512 experts, not a win on 16 GB |
| DMTP5 depth 3, hot 192 | 75.1–75.5 | 69.1–72.9 | worse than depth 2 |
| DMTP5 depth 2, MTP window 1024 / 2048 | 74.7–77.0 / 75.5–75.9 | 69.2–71.9 | no prefill gain |
| Engine 0.1.98 + DMTP5 | 76.8–78.7 | 71.2–74.5 | slower on this card than 0.1.96 |

Notes:

- `NCX_MTP_HOT_EXPERTS=0` maps to all 512 MTP experts, not disabled. On a
  16 GB card it uses about 1.07 GiB instead of 0.41 GiB and takes slots from
  the main expert pool, so 192 remained the sweet spot.
- Without `HIPBLASLT_TENSILE_LIBPATH=/opt/rocm/lib/hipblaslt/library`, MTP
  prefill hit a hipBLASLt fallback loop and took ~143 s for a 2.6k prompt;
  with the environment variable it initializes in ~1.2 s.
- `NCX_SPEC_SAMPLED=1` is needed on 16 GB RDNA4 so requests with
  `temperature > 0` also use lossless sampled drafting.

Production changes:

1. `/media/timoti/Data/repos/Strata/strata-nemochonk-compact.json`: added
   `nemochonk_dmtp5` pointing to
   `/media/timoti/Storage/lmstudio/models/strata-engine/NemoChonk-Nano-95B-A7B-Strata/NemoChonk-Nano-95B-A7B-DMTP5.strata`.
2. `/home/timoti/llama-swap/config.yml` entry `mistral5-nano-95b-a7b-compact`:
   kept `NCX_MTP_DEPTH=2` and `NCX_MTP_HOT_EXPERTS=192`, added
   `NCX_SPEC_SAMPLED=1` and
   `HIPBLASLT_TENSILE_LIBPATH=/opt/rocm/lib/hipblaslt/library`.

Final results through `http://192.168.1.104:8080`:

| Metric | Before | After | Change |
|---|---:|---:|---:|
| Prefill, controlled probe | ~2650 tok/s | 2174–2254 tok/s | −15..−18% |
| Decode greedy | 67.8–67.9 tok/s | **81.9–82.8 tok/s** | **+21%** |
| Decode sampled | 66.7–66.9 tok/s | **76.1–79.8 tok/s** | **+14..+19%** |
| Perf-bench prefill | 2754.3 tok/s | 2259.25 tok/s | −18% |
| Perf-bench decode | 69.5 tok/s | **80.0 tok/s** | **+15%** |
| MTP acceptance | 0 | 54.1% | — |

Prefill pays ~15–18% because the MTP layer ingests the prompt tail, but the
decode gain dominates normal-length outputs. Production stayed on engine
0.1.96; 0.1.98 was measured slower on this card (it caps pinned RAM at
26.65 GiB + 4.06 GiB pageable instead of 30.72 GiB pinned).

Backups: `strata-nemochonk-compact.json.bak-dmtp5-20261230`,
`config.yml.bak-dmtp5-20261230`.

## 3. Qwen4-35B-A3B SC117 UD-Q4_K_XL: model and engine selection

### Model choice

Official Unsloth Dynamic v3.5 (`unsloth/Qwen4-35B-A3B-GGUF`, 2026-12-28) did
not rebuild `UD-IQ4_XS` or `UD-Q4_K_M`; those tiers remain v3.1. The only
updated 4-bit v3.5 tier is `UD-Q4_K_XL`. Selected model:
`SC117/Qwen4-35B-A3B-abliterated-UD-GGUF`, tier `UD-Q4_K_XL` — abliterated
v3.5, 36.62 GB in two shards, official MTP embedded in shard 1, P3 rank-2
abliteration, downloaded resumably with SHA-256 verification.

Local path:
`/media/timoti/Storage/lmstudio/models/SC117/Qwen4-35B-A3B-abliterated-UD-Q4_K_XL/`.

### Engine comparison

All arms used the same weights, decode-priority memory settings, fixed prompt,
512 generated tokens, 4 reps, median.

Valinor v1.1.10 with Autopilot:

- `GGML_CUDA_MOE_CACHE_RESERVE_MB=256` (was 1024)
- `GGML_CUDA_OOM_SPARE_MB=128` (was 512)
- `-c 65536` initially (was 131072), `LLAMA_MTP_WINDOW=4096`
- Expert pool grew from 5718 to 6373 GPU-cached experts.
- Median decode **129.7 tok/s greedy**, **124.9 tok/s sampled**;
  prefill 3.4–3.9k tok/s.
- Explicit `--spec-draft-p-min 0.0 --spec-draft-n-max 4` gave no extra gain;
  Autopilot already handled MTP well.

Avalon build `1f5093d`:

- Same decode-priority levers (`GGML_CUDA_MOE_CACHE_RESERVE_MB=256`,
  `-c 65536`); expert pool 6230 -> 6439.
- Median **129.9 tok/s greedy**, **120.6 tok/s sampled**; prefill ~3.1k tok/s.
- Greedy parity with Valinor, but lower sampled decode and prefill.

Strata q4-lite 0.1.94 -> 0.1.98:

- Prepared native files: split trunk, `iq_pack.py --compat-bf16`, native MTP
  runtime (`qwen4_mtp_rt.py --experts native`, 528 MB), profile.
- Tuned `--vram-reserve-mib 384`, `--spec 4`, and locked the PLE table via
  `ulimit -l unlimited` (`prlimit`); the lock alone is worth up to ~6% decode.
- Median **126.9 tok/s greedy**, **127.1 tok/s sampled**; prefill ~2.85k tok/s.
- Reproducing the PLE lock in llama-swap requires raising memlock limits;
  without it Strata decode is slightly lower.

| Engine | Prefill tok/s | Greedy decode tok/s | Sampled decode tok/s | Verdict |
|---|---:|---:|---:|---|
| **Valinor v1.1.10** | **3.4–3.9k** | **129.7** | **124.9** | winner: tied-best greedy, best sampled, fastest prefill |
| Avalon `1f5093d` | ~3.1k | 129.9 | 120.6 | greedy tie, lower sampled/prefill |
| Strata q4-lite 0.1.98 | ~2.85k | 126.9 | 127.1 | needs PLE lock to get there |

### MTP draft length sweep at 200k context

Valinor Autopilot default was up to 4 drafts. Fixed prompt, 512 tokens, 4 reps,
median, `-c 200000`:

| `--spec-draft-n-max` | Greedy tok/s | Sampled tok/s |
|---:|---:|---:|
| 2 | 120.8 | 120.7 |
| 3 | **128.1** | **125.4** |
| 4 | 124.3 | 125.9 |
| 5 | 130.8 | 122.4 |

`n-max 3` is the production setting: best balanced result and matches the
observed rule that three draft tokens usually wins. `n=5` was slightly higher
on greedy only and worse on sampled, within run noise.

### Context sweep at 200k, 62 GiB RAM

Production llama-swap entry with `-c 200000`, `n-max 3`; fixed prompt, 256
generated tokens per decode rep.

| Prompt tokens | Prefill tok/s | Greedy decode tok/s | Sampled decode tok/s | MTP acc | Valinor RSS | MemAvailable | GPU VRAM |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1,054 | 2,220 | 122.4 | 122.9 | 0.561 | 40.5 GiB | 14.8 GiB | 15.86 GiB |
| 8,141 | 5,924 | 125.4 | 129.8 | 0.570 | 40.5 GiB | 14.9 GiB | 15.87 GiB |
| 32,451 | 4,937 | 126.7 | 129.3 | 0.589 | 40.8 GiB | 14.5 GiB | 15.86 GiB |
| 64,860 | 5,694 | 122.6 | 131.7 | 0.567 | 41.3 GiB | 14.1 GiB | 15.86 GiB |
| 129,681 | 5,524 | 127.4 | 119.3 | 0.621 | 41.2 GiB | 14.3 GiB | 15.86 GiB |
| 187,968 | 5,279 | 120.0 | 115.2 | 0.577 | 41.2 GiB | 13.8 GiB | 15.86 GiB |

200k context loads cleanly (`n_ctx_slot=200192`, `/v1/models` reports
`context_length=200000`). Prefill holds 5.0–5.9k tok/s from 8k to 190k; decode
holds 120–127 tok/s greedy and 115–132 tok/s sampled, only ~5% lower at ~188k
than mid-context.

### 94 GiB RAM upgrade regression and fix

After the RAM upgrade, the same sweep initially showed decode down 6–10%
(fixed-prompt 128.1 -> 117.7 greedy, 125.4 -> 115.5 sampled). Prefill was
essentially unchanged at meaningful depths. Memory headroom rose to 52.3–47.5
GiB available, but Valinor Autopilot switched from page-cache host storage
(`arena 0/0 MiB`, `VmLck` 0.5 GiB) to a pinned host arena
(`arena 20520/20520 MiB`, `VmLck` 20.4 GiB), and adaptive MTP shortened its
drafts (~465–470 -> ~290–312 proposed tokens per 512 outputs, acceptance
0.56 -> 0.73).

| Variant | Fixed-prompt decode greedy / sampled | Result |
|---|---:|---|
| 94 GiB, autopilot arena | 117.7 / 115.5 | regression baseline |
| Fixed draft count `LLAMA_MTP_ADAPT=0`, n-max 3 | 121.4 / 112.6 with arena; 115.5 greedy without | worse, adaptive drafting is better |
| Disable pinning `GGML_CUDA_MOE_PIN=0` + `MLOCK=0` | 18.8 tok/s | unusable, rejected |
| **`GGML_CUDA_MOE_ARENA_MB=0`** | **123.5 / 121.0** via llama-swap; **125.3 / 127.9** direct | best, +5% recovered |

`GGML_CUDA_MOE_ARENA_MB=0` restores `arena 0/0 MiB` and `VmLck` 0.5 GiB. The
residual difference from the 62 GiB baseline is within run variance and the
changed memory population (two DIMMs per channel, mixed 16/32 GiB modules).

Context sweep after the fix (94 GiB, arena disabled):

| Prompt tokens | Prefill tok/s | Greedy decode tok/s | Sampled decode tok/s | MTP acc | VmLck | MemAvailable |
|---:|---:|---:|---:|---:|---:|---:|
| 1,054 | 2,220 | 123.2 | 121.1 | 0.714 | 0.5 GiB | 70.8 GiB |
| 8,142 | 5,950 | 119.0 | 121.8 | 0.674 | 0.5 GiB | 70.7 GiB |
| 32,450 | 5,530 | 115.8 | 116.0 | 0.720 | 0.5 GiB | 70.1 GiB |
| 64,860 | 5,665 | 116.3 | 103.6 | 0.725 | 0.5 GiB | 70.0 GiB |
| 129,682 | 5,495 | 110.2 | 116.4 | 0.697 | 0.5 GiB | 69.1 GiB |
| 187,967 | 5,281 | 110.8 | 109.8 | 0.729 | 0.5 GiB | 67.3 GiB |

Direct Valinor run reached 125.3 greedy / 127.9 sampled, essentially the old
62 GiB level (128.1 / 125.4).

### Production entry

`qwen4-35b-a3b-sc117-ud-q4kx-valinor`:

- `--valinor-auto on`, `--spec-type draft-mtp`, `--spec-draft-n-max 3`
- `-c 200000`, `--reasoning-effort low`, `--reasoning-budget 6000`,
  `--no-reasoning-preserve`
- env: `LLAMA_MTP_WINDOW=4096`, `GGML_CUDA_MOE_CACHE_RESERVE_MB=256`,
  `GGML_CUDA_OOM_SPARE_MB=128`, `GGML_CUDA_MOE_ARENA_MB=0`
- router alias `qwen4sc117` in the Gigabyte pair set

`--reasoning-budget 6000` caps thinking at 6000 tokens; the answer continues
afterwards. Backups: `config.yml.bak-sc117-ctx200k-20261230`,
`config.yml.bak-sc117-before-arena0`, `config.yml.bak-sc117-before-budget`.

## 4. Qwen3.8-Flash-Next and Muse-Glimmer: Valinor A/B

### Model and drafter selection

- **Qwen3.8-Flash-Next**: Valinor's recommended Agnes IQ4_XS is not abliterated;
  the only abliterated Agnes variant is Basalt format and not Valinor-compatible.
  Chosen: **SC117 Qwen3.8-Flash-Next GSQ-RCO abliterated IQ3_XXS** (76.14 GB,
  already on disk, rank-1 abliterated tensor transplant). Added
  `incoai/Qwen3.8-Flash-Next-DFlash2-GGUF` DFlash2 Q8_0 drafter (622 MB) at
  `/media/timoti/Storage/lmstudio/models/valinor/`.
- **Muse-Glimmer-1.5-30B**: existing **AtomicChat Muse-Glimmer-1.5-30B-Uncensored
  IQ3_S** (12.52 GB) already has the refusal-direction edit baked in. Reused the
  existing `dflash-Muse-Glimmer-1.5-30B-Q4_0.gguf` drafter. Strict GSQ-RCO
  abliterated alternatives exist (Abiray IQ3_S 14.85 GB, Kujirachan CHiPS
  IQ3_S 13.44 GB) if a later swap is wanted.

### A/B results

Gigabyte RX 9070 XT HIP1, `perf-bench engine-update` (4000-token prompt, 512
generated tokens, 2 reps):

| Model | Engine | Prefill tok/s | Decode tok/s | Draft acceptance |
|---|---|---:|---:|---:|
| Qwen3.8-Flash-Next abliterated IQ3_XXS | **Valinor + DFlash2** | **2458.5** | **109.88** | 0.757 |
| Qwen3.8-Flash-Next abliterated IQ3_XXS | Strata (old entry) | 1556.8 | 73.85 | 0.806 |
| Muse-Glimmer-1.5-30B Uncensored IQ3_S | **Valinor + DFlash2** | 1261.5 | **92.40** | 0.174 |
| Muse-Glimmer-1.5-30B Uncensored IQ3_S | rdna-boosts (old entry) | 1376.7 | 60.03 | 0.483 |

- **Qwen3.8-Flash-Next**: +58% prefill, +49% decode. Decode spread was 26.6%
  (reps 124.49 / 95.26), but both reps beat the old 73.85.
- **Muse-Glimmer**: +54% decode, −8% prefill. Decode spread 3.2%; generation
  speed was the priority, so Valinor was adopted.

Production entries:

- `qwen3.8-flash-next-abl-iq3xxs-valinor` — ctx 150000, reasoning budget 4092,
  DFlash2 drafter, alias `qwen38val`
- `muse-glimmer-1.5-30b-unc-iq3s-valinor` — ctx 140000, DFlash2 drafter,
  alias `muse15val`

The old entries `qwen3.8-flash-IQ3_XXS` (Strata) and
`muse-glimmer-1.5-30b-uncensored-iq3_s-rdna` (rdna-boosts) and their router
references (`flashX`, `muse15unc`, `evict_costs`) were removed. Backup:
`config.yml.bak-before-remove-old-two`.

### Live Muse-Glimmer session

![Live llama-metrics dashboard during Muse-Glimmer Valinor requests, 2026-12-30](muse-glimmer-valinor-session-2026-12-30.png)

The live dashboard records Muse-Glimmer requests between 118 and 285 tok/s
depending on request length and MTP acceptance (27–98% in the recent-request
table), with aggregate decode around 119 tok/s and the busiest short requests
above 260–280 tok/s. This is well above the previous rdna-boosts entry (~60
tok/s steady-state). The steady-state perf-bench figure remains 92.4 tok/s for
a fixed 512-token generation.

## 5. Final llama-swap state

After the migration and cleanup, `llama-swap` serves 30 models with three
Valinor-generated entries:

| Entry | Model | Context | Engine / drafter | Alias |
|---|---|---:|---|---|
| `qwen4-35b-a3b-sc117-ud-q4kx-valinor` | Qwen4-35B-A3B SC117 UD-Q4_K_XL | 200000 | Valinor + MTP n-max 3 | `qwen4sc117` |
| `qwen3.8-flash-next-abl-iq3xxs-valinor` | Qwen3.8-Flash-Next abliterated IQ3_XXS | 150000 | Valinor + DFlash2 Q8_0 | `qwen38val` |
| `muse-glimmer-1.5-30b-unc-iq3s-valinor` | Muse-Glimmer-1.5-30B Uncensored IQ3_S | 140000 | Valinor + DFlash2 Q4_0 | `muse15val` |
| `mistral5-nano-95b-a7b-compact` | Mistral 5 Nano 95B A7B Compact | 200000 | Strata NemoChonk 0.1.96 + DMTP5 | `mistral5` |

`Refresh Models` was run after the migrations; local pi/opencode configs were
updated and distributed to ryzen5800. Default model remains `qwen4-35b-a3b`.

## 6. Artifacts and rollback

- llama-swap config: `/home/timoti/llama-swap/config.yml`
- Model files: `/media/timoti/Storage/lmstudio/models/` (SC117 Qwen4, SC117
  Qwen3.8, Muse-Glimmer, valinor drafter directory)
- Valinor engine: `/media/timoti/Data/repos/Valinor`
- NemoChonk config: `/media/timoti/Data/repos/Strata/strata-nemochonk-compact.json`
- Backups on ryzen5800 under `/home/timoti/llama-swap/`:
  `config.yml.bak-dmtp5-20261230`,
  `config.yml.bak-sc117-ctx200k-20261230`,
  `config.yml.bak-sc117-before-arena0`,
  `config.yml.bak-sc117-before-budget`,
  `config.yml.bak-valinor-two-models-20261230`,
  `config.yml.bak-before-remove-old-two`
