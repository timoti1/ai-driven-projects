# Qwen4-35B-A3B: embedded MTP vs DFlash2 drafter on strata-poly (HIP)

Measured 2026-12-07 on the two-GPU host (Gigabyte RX 9070 XT in the x16 slot,
Sapphire RX 9070 in the chipset x2 slot, Ryzen 7 5800). Companion tooling:
[`../perf-bench`](../perf-bench). Related:
[QWEN4_35B_A3B_TUNING_2026-12-05.md](QWEN4_35B_A3B_TUNING_2026-12-05.md) (engine choice),
[MTP_TUNING_2026-11-03.md](MTP_TUNING_2026-11-03.md) (earlier drafter sweep).

## Question

PolyStrata serves Qwen4-35B-A3B with its embedded MTP draft layer
(`blk.40.nextn`, weights inside the GGUF). The alternative is an external
DFlash2 drafter ([RadixArk/Qwen4-35B-A3B-Dflash2](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2),
5 causal GQA layers, 395M params, verification block of 8 = anchor + 7 proposals).
The [alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF](https://huggingface.co/alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF)
repo claims DFlash2 gives a good speedup. Test it on a typical programming/agent
task and, if DFlash2 wins and is compatible, apply it to every Qwen4 entry in
llama-swap.

## Test weights and the missing-shard trap

- Weights under test: **ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS** (15.5 GB, one
  shard; the same quant as the new llama-swap entries `qwen4-35b-a3b-ud-ISTA` /
  `-c2-ISTA`).
- **Repo trap**: both HF repos (ISTA-DASLab and alesha-pro) ship only
  `-00001-of-00002.gguf` although the metadata declares `split.count=2`. The
  missing shard 2 holds exactly one tensor, `per_layer_token_embd.weight`
  (11.5 GB). strata-poly refuses to start without it ("cannot open
  ...-00002-of-00002.gguf").
- **Fix**: shard 2 taken byte-for-byte from
  `Qwen4-35B-A3B-GGUF/UD-IQ4_XS/...-00002-of-00002.gguf` (same base model
  Qwen/Qwen4-35B-A3B; this tensor is identical across these quants — dtype and
  shape match). Verified: the model loads and generates. Copies live next to the
  weights in `/media/timoti/Storage/lmstudio/models/ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF/`
  and `.../alesha-pro/Qwen4-35B-A3B-GSQ-RCO-Uncensored-GGUF/`.

## Method

- Engine: PolyStrata `strata-poly` 0.1.66 (release-hip, gfx1200/1201) through
  `serve/server.py --engine strata`, OpenAI-compatible API.
- Benchmark: perf-bench `ab.py ab`, ~9.5K-token calibrated prompt (a realistic
  coding task: "find every real defect in the codebase"), 1024-token generation,
  3 reps x 2 rounds, interleaved.
- Arm A: default config (embedded MTP). Arm B: same + `--dflash2` pointing at the
  RadixArk safetensors directory (the engine takes a dir with config.json +
  model.safetensors directly; the `dflash2-q4_0-sel4.pack` from the alesha-pro
  repo is the format of their CUDA Strata fork and is not used here).
- Run configs: `strata-qwen4-ista-{llamaswap,dflash2}[-bench|-gpu1].json` and
  runner scripts `run-qwen4-*` in `/home/timoti/qwen4-ab/PolyStrata/terminal/`;
  A/B specs: `ab.qwen4-ista-dflash2.json` (GPU0), `ab.qwen4-ista-gpu1.json` and
  `ab.qwen4-df2-sweep-gpu1.json` (GPU1) in `../perf-bench`.
- Fairness note: GPU0 (Sapphire) is on the slow x2 chipset link, so absolute
  numbers there are lower than on Gigabyte; the MTP-vs-DFlash2 comparison within
  one card stays valid. During the GPU1 runs the production model was unloaded
  from llama-swap (single owner of GPU1) and reloaded automatically afterwards.

## Results, GPU1 (Gigabyte RX 9070 XT, x16), 2026-12-07

Protocol: 8K prompt / 1024 gen, 3 reps x 2 rounds (defaults sweep below: 3 reps
x 1 round, 512 gen).

| Arm | prefill (tok/s) | decode (tok/s) | draft acc | draft/out | notes |
|---|---|---|---|---|---|
| A-mtp-embedded | 976.4 (spread 7.5%) | **115.2** (spread 8.0%) | 0.714 | 0.679 | embedded MTP blk.40, ctx 32k, q8_0 KV |
| B-dflash2 (window 8) | 962.8 (spread 1.9%) | 106.3 (spread 4.6%) | 0.532 | 0.897 | `--dflash2` RadixArk, engine default |

Default DFlash2 **loses: decode −7.8%** at equal prefill. The drafter proposes
more tokens per output (draft/out 0.897 vs 0.679) but with clearly lower
acceptance (0.53 vs 0.71), and verifying 8-token blocks costs more than the
accepted guesses pay back.

### Draft-width sweep on GPU1 (the "maybe a different width wins?" question)

The local strata-poly build exposes `--window N` (verification width, default 8);
it has no separate `--spec`/`--draft-conf` knobs (those belong to the alesha-pro
CUDA fork). Sweep: 3 reps x 1 round, gen 512.

| Arm | prefill (tok/s) | decode (tok/s) | draft acc | vs A-mtp decode | notes |
|---|---|---|---|---|---|
| A-mtp | 965.4 | 109.8 | 0.753 | — | spread 25.8% (noisy round) |
| B-df2-w8 | 958.3 | 93.6 | 0.481 | −14.8% | default width, second sample |
| C-df2-w6 | 961.1 | 111.4 | 0.521 | +1.5% | `--window 6` |
| D-df2-w4 | 972.7 | **117.4** | 0.604 | **+6.9%** | `--window 4`, spread 2.8% |
| E-df2-w8-wmma | 966.2 | 106.5 | 0.547 | −3.0% | + `STRATA_DFLASH_WMMA=1` |

Narrowing the DFlash2 verification window helps monotonically (w8 → w6 → w4):
acceptance rises as the block shrinks, and short blocks are cheaper to verify.
The best DFlash2 arm (w4, 117.4) is nominally +6.9% over MTP in this round, but
the MTP baseline itself spread by 25.8% here — inside run-to-run noise, not a
proven win.

## Results, GPU0 (Sapphire RX 9070, x2), 2026-12-07

Protocol: 8K prompt / 1024 gen, 3 reps x 2 rounds, tag `ista-gpu0-sapphire`.

| Arm | prefill (tok/s) | decode (tok/s) | draft acc | vs A-mtp decode |
|---|---|---|---|---|
| A-mtp-embedded | 445.1 (spread 8.9%) | **102.1** (spread 2.5%) | 0.723 | — |
| B-dflash2 (window 8) | 446.4 (spread 7.8%) | 84.8 (spread 5.8%) | 0.557 | **−16.9%** |

On the x2 card default DFlash2 loses even harder (−16.9%): the wider verification
blocks cost more over the slow link's prefill/decode balance, with no acceptance
advantage to show for it.

## External corroboration

- PolyStrata `docs/SPLIT_ENGINE.md`: DFlash2 on the split engine is "measured
  faster on greedy code and JSON (+5 to +14%) and slower on sampled text and
  agent turns"; Auto keeps the MTP draft layer for that reason.
- PolyStrata `docs/DGX_SPARK_LINUX.md` (GB10): "A DFlash2 drafter is slower here
  than the MTP drafter (37 against 45 tok/s) and is not used".
- RadixArk card (SGLang, GB300, NVFP4 target): acceptance length on coding
  (SPEED-Bench) ~3.91, HumanEval ~4.5–4.9 — no same-hardware MTP comparison there.
- Local 2026-12-03 (llama.cpp rdna-boosts, Qwen3.8-27B dense): DFlash2 Q4 drafter
  beat MTP n3 — but that is a different model (dense 27B, not MoE A3B) on a
  different engine; on Qwen4 via strata-poly the picture is the opposite.

## Decision

**Keep the embedded MTP in every Qwen4 entry; do not apply DFlash2.**

- Default DFlash2 loses on both cards (−7.8% GPU1, −16.9% GPU0).
- The only arm that nominally beat MTP (DFlash2 `--window 4`, +6.9%) did so in a
  single noisy round against a baseline that spread 25.8%; at best it is a wash.
- Per the operating preference recorded 2026-12-07: when the drafter difference
  is absent or marginal, keep MTP — it needs no extra VRAM (the DFlash2 drafter
  costs ~0.4–0.9 GB on top of the weights and expert cache), which matters on
  these 17 GiB cards at 120k–200k contexts.
- "MTP with the optimal number of drafts" is the engine default here: window 8,
  built-in `blk.40.nextn` layer; no llama-swap change required.

## llama-swap entries touched by this work (context sizes = baselines)

| Entry | Weights | Context | Drafter |
|---|---|---|---|
| `qwen4-35b-a3b-ud-ISTA` | ISTA GSQ-RCO IQ3_XXS | 200k (same as `...-ud`) | embedded MTP |
| `qwen4-35b-a3b-ud-c2-ISTA` | ISTA GSQ-RCO IQ3_XXS | 100k/slot x 2 slots (same as `...-ud-c2`) | embedded MTP |
| `qwen4-35b-a3b-uncensored-iq3_xxs` | alesha-pro GSQ-RCO Uncensored IQ3_XXS (replaces the Heretic entry) | 120k (same as the old heretic entry) | embedded MTP |

Note on the uncensored entry: in the alesha-pro repo the "uncensored" behavior
comes from control-vector flags (`--control-vector-scaled` etc.) of their CUDA
Strata fork; the local strata-poly 0.1.66 build has no control-vector support, so
the entry runs the GSQ-RCO IQ3_XXS weights as published (same base quant as the
ISTA entry).

The DFlash2 drafter stays parked at
`/media/timoti/Storage/lmstudio/models/dflash2/Qwen4-35B-A3B-Dflash2/` in case an
engine update changes the picture.
