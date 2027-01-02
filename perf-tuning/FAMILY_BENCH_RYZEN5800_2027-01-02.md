# Model-family speed benchmark on ryzen5800, 2027-01-02

Baseline speed survey of one production representative per model family from
the current llama-swap config, measured on the Gigabyte RX 9070 XT (PCIe 4.0
x16) before a planned CPU/motherboard upgrade. Companion tooling:
[`../perf-bench`](../perf-bench). Hy4.1-flash single-GPU tuning is documented in
[HY41_FLASH_VALINOR_2027-01-02.md](HY41_FLASH_VALINOR_2027-01-02.md).

## 1. Test bench

### Host

| Component | Detail |
|---|---|
| Hostname | `ryzen5800` (`192.168.1.104`) |
| OS / kernel | Linux Mint 22.3, kernel `7.0.0-38-generic` x86_64 |
| CPU | AMD Ryzen 7 5800, 8 cores / 16 threads, Zen 3, AM4, max 4665 MHz, 256 KiB L1d + 256 KiB L1i per core, 4 MiB L2, 32 MiB L3, performance governor |
| Motherboard | Gigabyte B550 GAMING X V2, BIOS `FG` (2025-10-29) |
| RAM | 96 GB installed (4 DIMMs: 2×16 GB Kingston `KF436C18BBK2/32` + 2×32 GB DDR4-3600), running DDR4-3600, 94.2 GiB usable (`101,162,651,648` bytes) |
| Swap | 8 GiB |
| Storage | 1 TB Kingston SNV3S1000G NVMe (Storage) + 1 TB Vi3000 Internal NVMe (Data) |
| GPU driver / runtime | ROCm 10.2 packages, HIP `7.17.26434-0000000`, `gfx1201` |
| llama-swap | v277-1-g98b878 (`98b8780+`), service `llama-server`, port `8080` |
| llama-metrics | service `llama-metrics`, dashboard port `8090` |
| Valinor | `/media/timoti/Data/repos/Valinor`, v1.1.10 (`f5bd1a275`, llama.cpp 0.8.0-dev build 77) |
| rdna-boosts | `/media/timoti/Data/repos/llama.cpp-rdna-base/build/bin/llama-server` (r684, used by the dense Qwen3.8-27B entry) |

### GPUs and PCIe topology

Both GPUs are RDNA4 `gfx1201`, 56 compute units, 16 GiB VRAM (17,095,983,104
bytes), maximum GPU clock 2210 MHz, 210 W package power cap, VBIOS
`113-4E490TX-UP5`. ROCm reports the marketing name as `AMD Radeon RX 9070` for
both cards.

| Role | Card | Subsystem | PCIe link actually used | Notes |
|---|---|---|---|---|
| Family benchmark GPU | Gigabyte RX 9070 XT | Gigabyte `0x2425`, SKU `4E490TX` | **PCIe 4.0 x16** (`16.0 GT/s x16` upstream port `09:00.0`; GPU `0b:00.0` at `32.0 GT/s x16` downstream) | Pinned with `HIP_VISIBLE_DEVICES=1`; every family run below used this card only |
| Secondary GPU | Sapphire RX 9070 | Sapphire `0x4499`, SKU `4E490TX` | PCIe 3.0 x2 via chipset switch (`8.0 GT/s x2` upstream port `04:00.0`) | Not used for the family runs; used earlier for Hy4.1 TP=2 comparison |

`rocm-smi` confirms the active link rates: GPU 0 `8.0 GT/s x2`, GPU 1
`16.0 GT/s x16`. The Gigabyte card is the PCIe 4.0 x16 card in this stand.

### API and harness

- OpenAI-compatible API: `http://192.168.1.104:8080/v1` (llama-swap proxy; one
  model loaded at a time, automatic swap on request).
- Model listing: `GET /v1/models`; loaded model state: `GET /running`.
- Metrics dashboard: `http://192.168.1.104:8090/`.
- Harness: `perf-bench` `tests/engine-update.json` (`spec-decode`), cold
  prefill with a front cache-busting nonce, 512 generated tokens, 2 reps,
  warm decode, median reported, server-side `timings` used when available.
- Perf-bench uses greedy/fixed-seed requests for the engine-update suite
  (`temperature=0`, seed 42 where the endpoint accepts it); model sampling
  flags in llama-swap remain the current production values
  (`--temp 1.0 --top-p 0.95 --min-p 0.05`).

## 2. Representatives measured

All five entries are the current llama-swap production configs and all pin the
Gigabyte GPU (`HIP_VISIBLE_DEVICES=1`).

| Family | llama-swap model ID | Weights / quant | Engine + drafter | Context / KV |
|---|---|---|---|---|
| Qwen4 | `qwen4-35b-a3b` | Qwen4-35B-A3B abliterated UD-Q4_K_XL (SC117) | Valinor + DFlash2 Q8_0 | 200000, q8_0 K / q4_0 V |
| Qwen3.8 Flash Next | `qwen3.8-flash-next-swift15-abl-iq3s-valinor` | Swift 1.5 Qwen3.8-Flash-Next GSQ-RCO abliterated IQ3_S (SC117) | Valinor + DFlash2 Q8_0 | 200000, q8_0 K / q4_0 V |
| Qwen3.8 27B | `qwen3.8-27b-IQ3XXS-DFlash2` | Qwen3.8-27B GSQ-RCO IQ3_XXS Uncensored (RentedNoodle) | rdna-boosts r684 + DFlash2 Q4_K_M (n=5) | 90000, q4_0 K / q4_0 V |
| Muse Glimmer | `muse-glimmer-1.5-30b-unc-iq3s-valinor` | Muse-Glimmer-1.5-30B Uncensored IQ3_S (AtomicChat) | Valinor + DFlash2 tree Q4_0 | 140000, q8_0 K / q4_0 V |
| NemoChonk 95B | `mistral5-nano-95b-a7b-compact` | NemoChonk-Nano-95B-A7B-Preview GSQ-RCO IQ3_XXS (ISTA-DASLab) | Valinor + MTP MXFP4 | 200000, q8_0 K / q4_0 V |

## 3. Results

Measured 2027-01-02 through llama-swap `http://192.168.1.104:8080` with the
current configs. All runs were on the single Gigabyte RX 9070 XT.

| Family / model | Prompt tokens | Prefill tok/s (spread) | Decode tok/s (spread) | Draft acc | Draft/out | Acc/out |
|---|---:|---:|---:|---:|---:|---:|
| Qwen4 `qwen4-35b-a3b` | 3988 | **5437.77** (3.6%) | **161.90** (0.3%) | 0.6099 | 1.009 | 0.615 |
| Qwen3.8 Flash Next `qwen3.8-flash-next-swift15-abl-iq3s-valinor` | 4006 | **2202.86** (4.9%) | **106.90** (2.6%) | 0.8479 | 0.893 | 0.757 |
| Qwen3.8 27B `qwen3.8-27b-IQ3XXS-DFlash2` | 3979 | **1318.39** (0.1%) | **106.57** (0.6%) | 0.7861 | 0.986 | 0.775 |
| Muse Glimmer `muse-glimmer-1.5-30b-unc-iq3s-valinor` | 3727 | **1251.61** (0.8%) | **96.06** (5.3%) | 0.1842 | 3.971 | 0.731 |
| NemoChonk 95B `mistral5-nano-95b-a7b-compact` | 3594 | **3012.48** (4.3%) | **106.98** (1.6%) | 0.5373 | 0.929 | 0.499 |

Reference from the same day, same Gigabyte card (already documented separately):

| Model | Prompt tokens | Prefill tok/s | Decode tok/s | Draft acc |
|---|---:|---:|---:|---:|
| Hy4.1-flash single Gigabyte production | 3637 | 901.98 | 19.85 | 0.4245 |

### Quick ranking

- **Decode:** Qwen4-35B-A3B `161.9` > NemoChonk-95B `107.0` ≈ Qwen3.8-Flash-Next `106.9` ≈ Qwen3.8-27B `106.6` > Muse-Glimmer `96.1` > Hy4.1 `19.9`.
- **Prefill:** Qwen4-35B-A3B `5437.8` > NemoChonk-95B `3012.5` > Qwen3.8-Flash-Next `2202.9` > Qwen3.8-27B `1318.4` > Muse-Glimmer `1251.6` > Hy4.1 `902.0`.

### Per-model notes

- **Qwen4-35B-A3B** is the fastest overall: Valinor + DFlash2 Q8_0 gives
  5.4k prefill and 161.9 decode with 0.3% spread. Its 35B-A3B size and
  Q4_K_XL weights fit the 16 GB card's expert cache well.
- **Qwen3.8-Flash-Next Swift15** has the highest draft acceptance
  (`0.8479`) and a very high accepted tokens per output (`0.757`), delivering
  106.9 tok/s decode from a 125B-class MoE on one 16 GB card; prefill is
  2203 tok/s.
- **Qwen3.8-27B** on rdna-boosts + DFlash2 is the most stable run (0.1%
  prefill spread, 0.6% decode spread) and lands almost exactly on the
  Swift15 decode speed (`106.6` vs `106.9`) despite the different engine.
- **Muse-Glimmer 1.5 30B** is dense and uses the Valinor DFlash2 tree drafter;
  raw per-token acceptance is low (`0.1842`) because the tree drafts many
  tokens per step (`draft/out 3.971`, `acc/out 0.731`), yielding 96.1 decode.
- **NemoChonk 95B** (Mistral 5 Nano) is the strongest prefill runner-up at
  3012 tok/s and reaches 107.0 decode with MTP MXFP4 acceptance `0.5373` and
  0.499 accepted tokens per output.

## 4. Reproducibility and future CPU/motherboard comparison

To compare after a CPU/motherboard upgrade, keep the Gigabyte GPU in the
PCIe 4.0 x16 slot and keep the same llama-swap configs, then rerun:

```bash
cd /mnt/d/lmstudio/ai-driven-projects/perf-bench
for pair in \
  "qwen4-35b-a3b:family-qwen4-35b-a3b-cpu2" \
  "qwen3.8-flash-next-swift15-abl-iq3s-valinor:family-qwen3.8-flash-next-swift15-cpu2" \
  "qwen3.8-27b-IQ3XXS-DFlash2:family-qwen3.8-27b-cpu2" \
  "muse-glimmer-1.5-30b-unc-iq3s-valinor:family-muse-glimmer-cpu2" \
  "mistral5-nano-95b-a7b-compact:family-mistral5-nemo-cpu2"; do
  model="${pair%%:*}"; tag="${pair##*:}"
  python3 bench.py --host 192.168.1.104 --port 8080 --model "$model" \
    --tests tests/engine-update.json --tag "$tag" --repeat 2 --timeout 900 --gpu off
done
```

Record on the new stand before running: `lscpu`, `dmidecode -t memory`,
`dmidecode -t baseboard`, `uname -a`, PCIe link speed/width for the Gigabyte
slot (`cat /sys/bus/pci/devices/.../current_link_speed` and
`current_link_width`), `rocm-smi --showclocks --showmaxpower --showmeminfo vram`,
and confirm no game/background workload is competing for CPU cores. Compare
the same model IDs, prompt sizes (~4k), 512-token generation, and server
timings; prefill and decode are the primary numbers, with draft acceptance
recorded to detect drafter/config drift.

The current measurements are stored in `perf-bench/results/runs.csv` under
tags `family-qwen4-35b-a3b`,
`family-qwen3.8-flash-next-swift15`, `family-qwen3.8-27b`,
`family-muse-glimmer`, and `family-mistral5-nemo`.
