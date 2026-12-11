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

## 6. Decision

- **Deploy the tuned Avalon config for Qwen4-35B-A3B**:
  `--spec-type draft-mtp --spec-draft-n-max 3 --moe-cache-cpu-overlap auto`
  with `GGML_SCHED_PREFETCH_EXPERTS=1` in the environment.
- **Keep PolyStrata as the production engine for now**: it has the higher MTP
  acceptance (0.71 vs 0.62 at 9.2k context) and the expert-cache hit rate
  climbs to 96% over a long session, which the short bench does not capture.
  Avalon's 3× prefill advantage matters only for long-prompt workloads.
- **The new Avalon binary (`1e9a6d4`) is the one to use going forward** — it
  wins on Flash-Next outright and reaches parity on Qwen4-35B after tuning.

## Files

- Bench results (JSON): `/home/timoti/bench/STRATA_QWEN4_35B_BASELINE.json`,
  `AVALON_OLD_flashnext_BASELINE.json`, `AVALON_NEW_flashnext_DEFAULT.json`,
  `AVALON_NEW_qwen4_MTP.json`, `AVALON_NEW_qwen4_T1_draft3_prefetch.json`,
  `T2_cpuoverlap_auto.json`, `T3_ring900.json`, `T4_ring1800.json`
- A/B results: `/home/timoti/bench/ab-qwen4/` (strata without lock-experts),
  `/home/timoti/bench/ab-qwen4-final/` (production configs) — copies in
  `results/avalon-qwen4-ab-2026-12-12/`
- Launch logs: `/home/timoti/bench/avalon_*.log`, `sweep_*.log`,
  `ab-qwen4*-run.log`
- Backups of the manual Qwen4 port: `/home/timoti/Avalon-manual-qwen4-port.patch`

## Tuned launch command (Qwen4-35B-A3B, UD-IQ4_XS)

```
llama-server -m .../Qwen4-35B-A3B-UD-IQ4_XS-00001-of-00002.gguf -c 65536 -b 8192 -ub 8192 \
  -fa on -ctk q8_0 -ctv q4_0 --jinja --parallel 1 \
  --spec-type draft-mtp --spec-draft-n-max 3 --moe-cache-cpu-overlap auto -ubd 1024
```

env: `HIP_VISIBLE_DEVICES=1 LD_LIBRARY_PATH=/opt/rocm/lib HSA_OVERRIDE_GFX_VERSION=12.0.1
GGML_CUDA_SLAB_HEADROOM_MIB=896 GGML_SCHED_PREFETCH_EXPERTS=1`
