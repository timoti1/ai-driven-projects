# Qwen4-35B-A3B (UD-Q4_K_XL) on RDNA4: engine choice, PolyStrata config, deployed stanzas

Measured 2026-12-04/05 on the two-GPU host (Gigabyte RX 9070 XT in the x16 slot,
Sapphire RX 9070 in the chipset x2 slot, Ryzen 7 5800, 62 GiB RAM). Companion
tooling: [`../perf-bench`](../perf-bench). Related:
[MTP_TUNING_2026-11-03.md](MTP_TUNING_2026-11-03.md) (drafter sweep),
[STRATA_OPTIMIZATION.md](STRATA_OPTIMIZATION.md) (MoE engine notes),
[DENSE_27B_UNIFIED_2026-11-22.md](DENSE_27B_UNIFIED_2026-11-22.md) (engine choice on the
same host).

## TL;DR

- **PolyStrata 0.2.20-poly.10 is the winner for Qwen4-35B-A3B on this host**:
  **+68% decode** (113 vs 67.5 tok/s) over the llama.cpp master baseline, prefill on
  par (1308 vs 1299 tok/s). Single-GPU (Gigabyte), no conflict with the assistant on
  Sapphire.
- **The llama-swap entry is now `qwen4-35b-a3b-ud-polystrata-gigabyte`** (ctx 120k,
  q8_0 KV, kv-whole, expert-profile cache). The `qwen4` alias points to it. The old
  llama.cpp entry is kept as `qwen4-35b-a3b-ud-q4km-gigabyte` for rollback.
- **Dual-GPU PolyStrata buys prefill, not decode**: +34% prefill (1745 vs 1299), decode
  unchanged (112.9 vs 113.2, within noise). Decode is compute-bound on one card;
  layer-splitting does not add decode throughput.
- **Expert/KV-residency options are a wash at 120k context**: kv-whole vs
  kv-resident 20480 (± vram-reserve) all land at ~110 tok/s decode, ~1250–1300 tok/s
  prefill. The MoE expert cache (96–97% hit) dominates; KV residency and VRAM reserve
  do not move the needle.
- **Kindi was not viable for Qwen4 on this AMD box**: it is a CPU MoE engine
  (~13–18 tok/s on the Qwen3.6 family), and Qwen4 specifically needs NVIDIA (CUDA) +
  a Q4_K_M single-file GGUF (32.9 GB) which we do not have (we have UD-Q4_K_XL,
  2 shards, 36.2 GB).
- **MTP acceptance is higher on PolyStrata** (0.75 vs 0.44 on llama.cpp) — its embedded
  MTP drafts more effectively.

## 1. Test bench

| | |
|---|---|
| Host | two-GPU, Ryzen 7 5800, 62 GiB RAM |
| GPU 1 (HIP1) | Gigabyte RX 9070 XT, PCIe x16, 0B:00.0, 17.1 GiB |
| GPU 0 (HIP0) | Sapphire RX 9070, chipset x2, 06:00.0, 17.1 GiB |
| Model | Qwen4-35B-A3B-UD-Q4_K_XL (2 shards, 36.2 GB) + MTP Q4_K_M draft |
| Method | perf-bench `ab.py`, interleaved rounds, 8000-token calibrated prompt, 1024-token generation, 3 reps × 2 rounds, thinking off (`--reasoning-budget 0` on the llama.cpp arm; PolyStrata does not think) |
| Assistant | DFlash2-Sapphire on HIP0; unloaded for the A/B run, reloaded after |

## 2. Results at a glance (engine A/B, 2026-12-04)

| Arm | prefill (tok/s) | decode (tok/s) | MTP acc | vs baseline decode | notes |
|---|---|---|---|---|---|
| A-llama-baseline | 1298.8 (±1.4%) | 67.50 (±0.2%) | 0.444 | — | llama.cpp master, MTP n-max 3, ctx 120k, thinking off |
| B-poly-single | 1308.5 (±10.7%) | **113.20** (±5.2%) | 0.747 | **+67.7%** | PolyStrata 0.2.20-poly.10, single GPU (Gigabyte HIP1), ctx 32k |
| C-poly-dual | **1744.8** (±7.8%) | 112.90 (±1.3%) | 0.696 | +67.3% | PolyStrata dual GPU (Gigabyte+Sapphire), layer-split auto, ctx 32k |

Readout:

- **Decode: PolyStrata wins ~1.68×** (113 vs 67.5 tok/s), consistent across both
  rounds (spread ≤5%).
- **Prefill: single-GPU PolyStrata ≈ baseline** (1308 vs 1299); **dual-GPU PolyStrata
  is +34%** (1745 vs 1299).
- **Dual-GPU buys prefill, not decode** (112.9 vs 113.2, within noise). Decode is
  compute-bound on one card; splitting layers does not add decode throughput.
- **MTP acceptance higher on PolyStrata** (0.75 vs 0.44).

## 3. Expert / KV-residency A/B (2026-12-05)

The Strata engine's int8-KV reference config (`strata-iq3xxs-abl.json`) uses
`--kv int8 --kv-resident 20480 --vram-reserve-mib 704 --expert-cache auto`. For Qwen4
(`qwen4exp`), the PolyStrata engine wants `--kv q8_0` — the `int8`/`int8k` variants are
Gemma 4's, and the engine rejects them for this arch. We A/B'd the KV-residency and
VRAM-reserve options at ctx 120k (the context the user needs, not 32k):

| Arm | prefill (tok/s) | decode (tok/s) | MTP acc | config |
|---|---|---|---|---|
| A-kv-whole | 1251.0 (±1.1%) | 109.8 (±1.9%) | 0.729 | `--kv-whole --kv q8_0` (KV reserves the whole 120k in VRAM) |
| B-kv-resident-20480-reserve512 | 1299.7 (±0.1%) | 110.2 (±1.1%) | 0.707 | `--kv-resident 20480 --vram-reserve-mib 512` |
| C-kv-resident-20480-reserve256 | 1284.0 (±3.6%) | 108.7 (±1.6%) | 0.710 | `--kv-resident 20480 --vram-reserve-mib 256` |

Readout: **all three land at ~110 tok/s decode, ~1250–1300 tok/s prefill — within
noise.** The expert cache (96–97% hit) dominates; the KV residency and VRAM reserve do
not move the needle at 120k. The `--kv-whole` config is the simplest and good enough.
The 120k context fits in VRAM with q8_0 KV: **16.6/17.1 GiB** at load.

## 4. Engine landscape

| Engine | Qwen4 status | Notes |
|---|---|---|
| **PolyStrata 0.2.20-poly.10** | **Winner** | strata engine, HIP gfx1201, embedded MTP (blk.40), expert-profile cache. +68% decode vs llama.cpp. |
| llama.cpp master (HIP gfx1201) | baseline | MTP n-max 3, ctx 120k, q8_0/q4_0 KV, 9 GiB GPU expert cache. 67.5 tok/s decode. |
| Strata 0.2.23 (strata 0.1.70) | reference | int8 KV, kv-resident 20480, vram-reserve 704, expert-cache auto, ctx 150k (Qwen3.8-Flash-Next, not Qwen4). |
| Kindi (ahtx/kindi) | not viable for Qwen4 here | CPU MoE engine (~13–18 tok/s on the Qwen3.6 family); Qwen4 needs NVIDIA + Q4_K_M single file (32.9 GB), which we do not have. |

## 5. The deployed llama-swap config

The winning PolyStrata engine config
(`/home/timoti/qwen4-ab/PolyStrata/terminal/strata-qwen4-llamaswap.json`):

```
--model <Qwen4-35B-A3B-UD-Q4_K_XL shard 1>
--max-context 120000
--expert-profile <pack>/expert-profile.txt
--conversation-cache-mib auto
--kv-whole
--kv q8_0
```

Served by `serve/server.py --engine strata` on the Gigabyte card (HIP1). The
llama-swap stanza:

```yaml
qwen4-35b-a3b-ud-polystrata-gigabyte:
  name: qwen4-35b-a3b-ud-polystrata-gigabyte
  description: '... ctx 120k, q8_0 KV (kv-whole), MTP embedded, expert-profile cache ...'
  capabilities:
    context: 120000
    tools: true
  cmd: >-
    <python> <serve/server.py> --engine strata --config <strata-qwen4-llamaswap.json>
    --host 0.0.0.0 --port ${PORT}
  env:
  - HIP_VISIBLE_DEVICES=1
  checkEndpoint: /props
  useModelName: qwen4
  ttl: 1800
```

- `checkEndpoint: /props` — the PolyStrata server returns 200 on `/props` only once the
  engine is loaded (the real readiness signal; `/health` is not enough).
- `useModelName: qwen4` — rewrites the request's model field to `qwen4` (PolyStrata
  answers any model name).
- The `qwen4` alias points to this entry. The old llama.cpp entry
  `qwen4-35b-a3b-ud-q4km-gigabyte` is kept for rollback.
- **Requires a llama-swap restart to apply** (not running with `--watch-config`).

## 6. Session history (2026-12-03/05)

- **2026-12-03** — llama-swap config work: baseline llama.cpp entry for Qwen4-35B-A3B
  (ctx 120k, MTP n-max 3, q8_0/q4_0 KV, 9 GiB expert cache). Kindi tested on the
  Qwen3.6-35B family (CPU, ~13–18 tok/s, MTP drafting on, 21–28 GB repacked into RAM).
- **2026-12-04** — PolyStrata 0.2.20-poly.10 set up (HIP engine, SHA verified).
  Baseline + PolyStrata single-GPU + dual-GPU benchmarks. A/B via `ab.py` (8k prompt /
  1024 gen, 3 reps × 2 rounds, thinking off): PolyStrata wins decode +68%, prefill on
  par (single) / +34% (dual). llama-swap entry created, `qwen4` alias repointed.
- **2026-12-05** — context raised to 120k (was 32k). KV set to q8_0 (the Strata int8
  equivalent for `qwen4exp`). Expert/KV-residency A/B (kv-whole vs kv-resident 20480 ±
  reserve): a wash. Entry renamed to `qwen4-35b-a3b-ud-polystrata-gigabyte`.

## 7. Open items

- **Restart llama-swap** to apply the alias change (not running with `--watch-config`).
- **Dual-GPU** is the pick if long-prompt prefill is the bottleneck and both cards can
  be spared; otherwise single-GPU is the default.
- **Kindi for Qwen4** needs a Q4_K_M single-file GGUF (32.9 GB) + NVIDIA; revisit if
  the model is re-quantized.
- The 120k context fits in VRAM with q8_0 KV (16.6/17.1 GiB); if the card gets tighter,
  `--kv q4_0` or `--kv-resident` frees VRAM.
