# Audit 2026-11-01 — raw measurement data

Raw output behind the tables in `AVALON_OPTIMIZATION_AND_STRATA_COMPARISON.md`:
methodology in §4, dense-model matrices in §5, the 125B head-to-head in §6, and the
PCIe slot test in §7. Reproduction scripts are `orchestrate-*.sh` in this directory.

The document is the record; these files are the per-measurement detail behind it. Both
`perf-tuning/results/` and `perf-bench/results/` are gitignored.

## Methodology used for these files

| Condition | Value | Why |
|-----------|-------|-----|
| Sampling | `temperature=0` (greedy) | Non-zero temperature makes repeats generate different tokens, so repeats do not measure the same work. Earlier rounds used 0.6. |
| Early stop | `min_tokens=n`, `ignore_eos=true` | Free EOS let completions vary 96…128 tokens between repeats. |
| Generation length | 512 tokens (was 128) | 128 tokens is dominated by per-request overhead, not steady-state decode. |
| Prompt sizes | 512, 2048, 8192, 16384 | Long prompts expose KV-cache / memory-bandwidth behaviour. |
| Repetitions | 3 | Enough because the per-repeat load is larger; stddev at pp8192/pp16384/tg512 is 0.0–1.5%. |
| Device pinning | HIP: `-dev ROCm0` with `HIP_VISIBLE_DEVICES=1`. Vulkan: `-dev Vulkan1` | `RADV_DEVICE=1` does **not** restrict devices; llama.cpp still sharded across both GPUs (`devices=auto`). |
| Model residency | one 125B MoE at a time | Two 125B engines with CPU expert offload do not fit in 62 GB; prefill collapsed to 3.7 tps. |
| Batch / ubatch | `-b 4096 -ub 2048`, flash-attn on, KV f16 | Same across all engines. |

**Do not compare `pp512` across engines.** It carries 5–14% noise even under this
methodology (±19% under the old one). Compare `pp8192`, `pp16384`, `tg512`.

## Files

### `clean-gpu1/` — llama-bench matrix, GPU 1 (Gigabyte, PCIe x16), pinned, r=3
`b_<engine>_<model>.csv` — stock llama-bench CSV (one row per measurement, with
`avg_ts` / `stddev_ts`). Engines: `rdna101` (rdna-boosts + ROCm 10.1), `rdna713`,
`rdna717`, `b1347_717` (vanilla llama.cpp), `stock101` (stock rocm-llama fork),
`vulkan1` (llama-latest Vulkan, single card). Models: `27b` = Qwen3.8-27B IQ3_XXS,
`4b` = Spark-X2.6-4B IQ4_XS.

Avalon is absent here on purpose: its 125B Flash-Next model needs a ~55 GB buffer
allocation and `llama-bench` has no CPU-expert offload, so it cannot be measured this way.

### `sapphire-x2/` — same engines on GPU 0 (Sapphire, PCIe 3.0 x2), §7

**Corrected methodology (use these):** `a_<engine>_<model>_x2.csv` — stock llama-bench
CSV, same engines and models as `clean-gpu1/`, greedy, `tg=512`, r=3, pinned with
`-dev ROCm0` + `HIP_VISIBLE_DEVICES=0` and `-dev Vulkan0`. `batchA.log` is the harness
output. Compare against `clean-gpu1/` for the x2/x16 ratio (§7.1).

`b_slot-strata-x2.csv` — perf-bench rows, tag `slot-strata-x2`: Strata 125B through
llama-swap on the Sapphire slot (§7.2). Baseline for comparison is
`http-125b/avalon-vs-strata-125b.csv`, tag `audit-strata-alone-r3` (same path, x16 card).

The `detail` field of those rows carries `elapsed=<seconds>`, which is what makes the
decomposition in §7.3 possible: the x2 prefill wall times (14.07 / 24.14 / 26.24 / 29.25 s
for 383 / 1380 / 5380 / 10709 tokens) separate a ~23 s fixed per-request cost from a
1770 tps marginal rate. Read the wall times, not just `value`, when working with this file.

**Superseded (old methodology, keep for history only):** `gpu0_<engine>_<model>.csv` —
`tg=128`, Vulkan unpinned, taken while the agent's Avalon 125B held the other card.
Vulkan rows there are unusable (`devices=auto` → both GPUs).

The Avalon-on-x2 run never completed: the machine hard-froze while Avalon's 125B loaded
(RAM exhaustion, §7.5 and §12.3) and had to be power-cycled, which wiped `/tmp` — the
batch B logs and the Sapphire llama-swap config are gone. The Strata rows above were
already committed to `perf-bench/results/runs.csv` before the freeze and are intact.

### `http-125b/` — 125B head-to-head through llama-swap, §6
- `avalon-vs-strata-125b.csv` — perf-bench rows, tags `audit-avalon-alone-r3` and
  `audit-strata-alone-r3` (greedy, 512-token generations, r=3, one model resident).
- `strata-alone.log`, `strata-run.log` — full harness output and orchestration log.

Avalon-alone rows were produced while Avalon was the only resident model. The earlier
Avalon round in `orchestrate-engines.sh` step 4 is **invalid** (Strata was resident at
the same time; prefill dropped to 2.5 tps).

## What is *not* in these files

- **Avalon on the x2 slot.** The load froze the machine; no data exists (§7.5).
- **A proven cause for the ~23 s fixed cost** on x2 prefill. The cost is measured to 0.1%
  but its origin is unresolved — see §7.4 for the two candidate explanations and the
  experiment that would separate them.

## Files that were lost

The batch B logs, the Sapphire llama-swap config, and everything else in `/tmp` were lost in
the freeze. `orchestrate-slot-x2.sh` is reconstructed from the archived logs and the
harness invocations, and adds the memory guard that was missing.

## Reproducing

```bash
# engine matrix on GPU1 (unloads the resident model; run detached)
bash orchestrate-engines.sh
# Strata alone through llama-swap
bash orchestrate-strata.sh
# HTTP bench with the fixed harness
cd ~/ai-driven-projects/perf-bench
python3 bench.py --host 127.0.0.1 --port 8080 --model <model-id> \
  --tests prefill,tests/long.json --tag mytag --repeat 3 --timeout 900
```
