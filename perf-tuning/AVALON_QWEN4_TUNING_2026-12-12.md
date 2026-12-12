# Qwen4-35B-A3B: Avalon update (dd02d7d → 1e9a6d4) and tuning to PolyStrata parity

Measured 2026-12-11/12 on the two-GPU host (Gigabyte RX 9070 XT in the x16 slot,
Sapphire RX 9070 in the chipset x2 slot, Ryzen 7 5800, 62 GiB RAM). Companion
tooling: [`../perf-bench`](../perf-bench). Related:
[QWEN4_35B_A3B_TUNING_2026-12-05.md](QWEN4_35B_A3B_TUNING_2026-12-05.md) (engine
choice), [DFLASH2_VS_MTP_QWEN4_2026-12-07.md](DFLASH2_VS_MTP_QWEN4_2026-12-07.md)
(MTP vs DFlash2 on strata-poly), [AVALON_BENCHMARK_RESULTS.md](AVALON_BENCHMARK_RESULTS.md).

## Key takeaways

- **The updated Avalon (commit `1e9a6d4`, 85 commits ahead of the deployed
  `dd02d7d`) is worth deploying on its own**: +19.6% prefill and +2.8% decode on
  Qwen3.8-Flash-Next with identical launch arguments.
- **On Qwen4-35B-A3B the new Avalon started 8.9% behind PolyStrata** on decode
  (129.7 vs 142.3 tok/s, bench2 harness). The gap was closed by three
  configuration changes, not by a second engine:
  `--spec-draft-n-max 3` + `GGML_SCHED_PREFETCH_EXPERTS=1` +
  `--moe-cache-cpu-overlap auto`.
- **Final interleaved A/B (9.2k-token warm decode, 3 reps × 2 rounds): parity on
  decode** (119.3 vs 120.6 tok/s, −1.1% = noise) **and 3.0× faster prefill**
  (4093 vs 1355 tok/s).
- **`--lock-experts` on PolyStrata is worth ~15%** (142.3 vs 124.3 tok/s in the
  same harness) — the strata arm without it lost most of its lead.
- **CPU contention is the main measurement hazard on this host**: the assistant
  session (DaisyRose-27B on the display card) competes for CPU, and MTP
  acceptance is especially sensitive to it (Avalon MTP acc dropped 0.82 → 0.58
  under contention). Clean numbers require the assistant to be idle during the
  run.

## 1. Update and rebuild

- Repo: `/home/timoti/Avalon-new-build/Avalon-latest`, `dd02d7d` → `1e9a6d4`
  (85 commits). Local uncommitted changes (manual Qwen4-35B port) were preserved
  at `/home/timoti/Avalon-manual-qwen4-port.patch` + a git stash, then dropped —
  upstream already contains the same Qwen4-35B support.
- Rebuild for `gfx1201` (RX 9070, RDNA3.5) with the same flags as the deployed
  binary: `build-1e9a6d4/bin/llama-server` (commit `1e9a6d4`, Clang 24.0.0).
  Old build kept at `build-dc6169a/` for rollback.

## 2. Qwen3.8-Flash-Next: old vs new Avalon (same args)

bench2 harness (3 coding prompts, ~2.2k-token context, 3 reps), same launch
arguments for both binaries.

| Metric | Old Avalon (`dd02d7d`) | New Avalon (`1e9a6d4`) | Change |
|---|---|---|---|
| Prefill | 902.7 tok/s | **1080.2 tok/s** | **+19.6%** |
| Decode | 70.6 tok/s | **72.6 tok/s** | +2.8% |
| MTP acceptance | 87.1% | 84.3% | −2.7% |

The prefill gain is the meaningful one (long-prompt workloads); the small MTP
acceptance loss does not offset it.

## 3. Qwen4-35B-A3B: baseline comparison (new Avalon vs PolyStrata)

Same weights on both engines: `Qwen4-35B-A3B-UD-IQ4_XS` (2 shards, 32.0 GB,
MTP head grafted in). bench2 harness, ~2.2k-token context, 3 reps.

| Arm | Decode (tok/s) | MTP acc | Notes |
|---|---|---|---|
| PolyStrata 0.2.20-poly.10 + `--lock-experts` | **142.3** | 0.854 | production config, GPU1 |
| New Avalon, `--spec-draft-n-max 2` (default) | 129.7 | 0.822 | −8.9% |

Routing note: Qwen4-35B-A3B activates **top-3 of 256 experts** per token, so the
`TAIL_SKIP=7` trick from Qwen3.8-Flash-Next (top-10 of 512) is meaningless here
— positions 7+ do not exist. The engine already forces it OFF for
`LLM_TYPE_35B_A3B`; do not port that setting between the two models.

## 4. Tuning sweep (bench2, ~2.2k ctx, 3 reps)

| Config | Decode (tok/s) | MTP acc | vs default |
|---|---|---|---|
| draft2, no extras (baseline) | 129.7 | 0.822 | — |
| T1: draft3 + `GGML_SCHED_PREFETCH_EXPERTS=1` | 138.7 | 0.782 | +6.9% |
| **T2: T1 + `--moe-cache-cpu-overlap auto`** | **141.1** | **0.808** | **+8.8%** |
| T3: T1 + `GGML_CUDA_MOE_RING_PREFILL=900` | 139.9 | 0.795 | +7.7% |
| T4: T1 + `GGML_CUDA_MOE_RING_PREFILL=1800` | 139.3 | 0.791 | +7.4% |
| PolyStrata + `--lock-experts` (reference) | 142.3 | 0.854 | +9.6% |

Notes:

- `GGML_CUDA_MOE_CACHE_BUDGET_MB` does not exist in this build — the expert-cache
  budget is computed automatically (log: pool 13310 MiB, hit rate climbs
  81% → 96% over time).
- `GGML_CUDA_MOE_RING_PREFILL` (900/1800 MiB) gives nothing over the default on
  this model — the ring is already the working path (disabling it entirely
  sends the model to CPU, 2 tok/s).
- `--moe-cache-cpu-overlap auto` is the only extra knob that adds on top of
  draft3 + prefetch (+1.7% over T1).

## 5. Final interleaved A/B (9.2k-token warm decode, 3 reps × 2 rounds)

perf-bench `ab.py ab`, interleaved A/B rounds, GPU1 free, assistant idle.

| Arm | Prefill (tok/s) | Decode (tok/s) | MTP acc | draft/out |
|---|---|---|---|---|
| **A-avalon-tuned** (draft3 + prefetch + cpu-overlap auto) | **4092.7** (±6.0%) | 119.32 (±9.4%) | 0.622 | 1.002 |
| **B-poly-prod** (`--lock-experts`) | 1354.5 (±1.5%) | **120.60** (±3.1%) | 0.710 | 0.690 |
| Δ | Avalon **3.0×** | **−1.1% (noise)** | — | — |

Control arm (same protocol, PolyStrata **without** `--lock-experts`):
124.3 tok/s decode, 1348.5 tok/s prefill — i.e. `--lock-experts` is worth
~15% on strata, and its absence had previously explained most of the "Avalon
behind" picture.

Fairness notes:

- Both arms run the same weights, same port, same prompt (9.2k calibrated).
- The bench's GPU sampler reported <5% utilization on both cards during
  measurement (bursty decode kernels between samples); VRAM confirms the model
  is on GPU1 (16.3 GiB).
- The earlier "degraded" numbers (Avalon ~109, strata ~111 tok/s) were
  CPU-contention artifacts from the assistant session generating on the
  display card simultaneously; they are not engine results.

## 6. 3-bit IQ3_XXS Uncensored: Avalon vs PolyStrata

Same interleaved A/B protocol (9.2k-token warm decode, 3 reps × 2 rounds,
GPU1, assistant idle) on the **3-bit** quant
`Qwen4-35B-A3B-GSQ-RCO-Uncensored-IQ3_XXS` (alesha-pro, 25.2 GB, MTP head
grafted). Avalon arm uses the same tuned config as the 4-bit entry plus
`GGML_CUDA_MOE_CACHE_RESERVE_MB=1024` (see §7).

| Arm | Prefill (tok/s) | Decode (tok/s) | MTP acc | draft/out |
|---|---|---|---|---|
| **A-avalon-tuned** (draft3 + prefetch + cpu-overlap auto + reserve 1024) | **4360.7** (±4.4%) | 113.12 (±4.2%) | 0.479 | 1.148 |
| **B-poly-prod** (`--lock-experts`) | 993.5 (±0.3%) | **115.15** (±10.0%) | 0.701 | 0.640 |
| Δ | Avalon **4.4×** | **−1.8% (noise)** | — | — |

The 3-bit model reproduces the 4-bit pattern: **decode parity** (strata +1.8%,
within its 10% spread) and a large **Avalon prefill lead** (4.4×). Strata keeps
the higher MTP acceptance (0.70 vs 0.48) but with a much lower draft/out
(0.64 vs 1.15), so the two engines trade draft efficiency against acceptance
and land at the same decode rate.

## 7. VRAM reserve for 120k context (Avalon issue #14)

The 3-bit dense model (13.8 GiB) + preallocated KV (1.3 GiB) leaves little
VRAM for the prefill graph. The MoE expert cache auto-sizes to
`free − reserve` (default reserve ≈ 400 MiB), so it eats every free byte and
the prefill graph OOMs on a long prompt — exactly the failure in
[Avalon issue #14](https://github.com/freriadoc/Avalon/issues/14) (same card:
RX 9070 XT, gfx1201, 16 GB).

`GGML_CUDA_MOE_CACHE_BUDGET_MB` caps the pool but does **not** fix it: the pool
still grows to the budget, leaving the same small remainder. The correct knob
is `GGML_CUDA_MOE_CACHE_RESERVE_MB`, which sizes the pool to leave that much
free for KV + prefill graph.

Stress test (3-bit model, `-c 120000`, `-ub 8192`):

| reserve | pool (MiB) | free after load | 110k-token prefill + decode |
|---|---|---|---|
| 512 | 13178 | 448 | **OOM** |
| 768 | ~12900 | ~100 | **OOM** at 110k |
| **1024** | 12690 | 934 | **survives** (answered correctly) |
| 2048 | 11640 | ~1985 | survives (more headroom than needed) |

**`reserve=1024` is the minimum that survives a near-full 110k-token context
plus a follow-up decode** (3945 tok/s prefill, 73 tok/s decode, answered
"Four." correctly). It leaves less dead VRAM than 2048, so the expert pool is
bigger (better hit rate). Both llama-swap records use `reserve=1024`.

## 8. Decision

- **Deploy the tuned Avalon config for Qwen4-35B-A3B**:
  `--spec-type draft-mtp --spec-draft-n-max 3 --moe-cache-cpu-overlap auto`
  with `GGML_SCHED_PREFETCH_EXPERTS=1` in the environment.
- **The new Avalon binary (`1e9a6d4`) is the one to use going forward** — it
  wins on Flash-Next outright and reaches parity on Qwen4-35B after tuning.
- **3-bit IQ3_XXS Uncensored**: Avalon reaches decode parity with PolyStrata
  and is 4.4× faster on prefill — same verdict as the 4-bit quant. Use
  `GGML_CUDA_MOE_CACHE_RESERVE_MB=1024` for the 120k-context records.

## 9. Final llama-swap config (2026-12-12)

Two Qwen4-35B-A3B Avalon entries, one per GPU, in independent routing groups
so they can run simultaneously without evicting each other:

| llama-swap name | Quant | GPU | Routing var | Group |
|---|---|---|---|---|
| `avalon-qwen4-35b-a3b` | UD-IQ4_XS (4-bit, 29.8 GB) | Gigabyte HIP1 (x16) | `qwen4avalon` | Gigabyte |
| `qwen4-35b-a3b-uncensored-iq3_xxs` | GSQ-RCO-Uncensored IQ3_XXS (3-bit, 25.2 GB) | Sapphire HIP0 (x2) | `qwen4h` | Sapphire |

Both use the same tuned Avalon launch (draft3 + prefetch + cpu-overlap auto +
reserve 1024, ctx 120k, parallel 1, q8_0 K / q4_0 V). The 3-bit entry replaces
the former PolyStrata `strata` record in place (same `useModelName: qwen4h`,
same API name) so existing clients see no change.

Routing matrix (`pair` set): one model from the Gigabyte group can coexist
with one from the Sapphire group, and `three` adds the CPU group on top.
The two Qwen4 Avalon entries sit in different groups, so a 4-bit session on
Gigabyte and a 3-bit session on Sapphire can run at the same time.

The former duplicate `avalon-qwen4-35b-a3b-iq3xxs` (3-bit on Gigabyte) was
removed — the 3-bit model now lives on Sapphire, matching the original
strata record's GPU assignment.

## 10. Vision (mmproj)

The `1e9a6d4` binary carries the `mtmd` multimodal stack (`-mm/--mmproj`
flag present), and both Qwen4-35B model directories ship a matching
`mmproj-F16.gguf` (899 MB, GGUF v3, `clip.vision.*` metadata for
Qwen4-35B-A3B). So vision is supported by both the engine and the weights.

**But a local `-m /path/model.gguf` does not auto-load the projector.**
`params.mmproj.path` is only assigned from the `--mmproj` CLI flag or from
the HF download plan (which requires `-hf`); there is no local sibling-file
scan. With a bare local `-m`, `has_mmproj` stays false and the server loads
text-only. So both entries pass `--mmproj .../mmproj-F16.gguf` explicitly.

VRAM impact: the F16 projector is loaded into VRAM at startup (~0.9 GiB).
The expert pool auto-sizes to `free − reserve`, so the pool simply shrinks
by ~0.9 GiB (slightly lower hit rate) — the `reserve=1024` headroom for the
prefill graph is unchanged, so text prefill does not OOM. Image prefill
(vision encoder activations, bounded by `--image-max-tokens`) adds extra
peak VRAM on top; if image processing OOMs at high context, bump
`GGML_CUDA_MOE_CACHE_RESERVE_MB` or lower `--image-max-tokens`.

## Files

- llama-swap config: `/home/timoti/llama-swap/config.yml` (entries
  `avalon-qwen4-35b-a3b` + `qwen4-35b-a3b-uncensored-iq3_xxs`, routing vars
  `qwen4avalon` + `qwen4h`)
- Bench results (JSON): `/home/timoti/bench/STRATA_QWEN4_35B_BASELINE.json`,
  `AVALON_OLD_flashnext_BASELINE.json`, `AVALON_NEW_flashnext_DEFAULT.json`,
  `AVALON_NEW_qwen4_MTP.json`, `AVALON_NEW_qwen4_T1_draft3_prefetch.json`,
  `T2_cpuoverlap_auto.json`, `T3_ring900.json`, `T4_ring1800.json`
- A/B results: `/home/timoti/bench/ab-qwen4/` (strata without lock-experts),
  `/home/timoti/bench/ab-qwen4-final/` (production configs, 4-bit) — copies in
  `results/avalon-qwen4-ab-2026-12-12/`; 3-bit IQ3_XXS A/B in
  `results/ab-qwen4-iq3xxs-avalon-vs-strata.json`
  (`/home/timoti/bench/ab-qwen4-iq3xxs/`)
- Launch logs: `/home/timoti/bench/avalon_*.log`, `sweep_*.log`,
  `ab-qwen4*-run.log`
- Backups of the manual Qwen4 port: `/home/timoti/Avalon-manual-qwen4-port.patch`

## Tuned launch command (Qwen4-35B-A3B, UD-IQ4_XS)

```
llama-server -m .../Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf \
  --mmproj .../mmproj-F16.gguf \   # vision (see §10); local -m does not auto-load it
  -c 120000 -b 8192 -ub 8192 -fa on -ctk q8_0 -ctv q4_0 --jinja --parallel 1 \
  --spec-type draft-mtp --spec-draft-n-max 3 --moe-cache-cpu-overlap auto -ubd 1024
```

env: `HIP_VISIBLE_DEVICES=1 LD_LIBRARY_PATH=/opt/rocm/lib HSA_OVERRIDE_GFX_VERSION=12.0.1
GGML_CUDA_SLAB_HEADROOM_MIB=896 GGML_SCHED_PREFETCH_EXPERTS=1
GGML_CUDA_MOE_CACHE_RESERVE_MB=1024` (reserve for 120k context, see §7)
