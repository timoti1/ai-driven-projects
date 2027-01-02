# Hy4.1-flash CHiPS-Abliterated: Strata vs Valinor migration, 2027-01-02

Measured 2027-01-02 on ryzen5800 (Sapphire RX 9070 in the chipset x2 slot,
Gigabyte RX 9070 XT in the PCIe x16 slot, Ryzen 7 5800, 94 GiB RAM).
Companion tooling: [`../perf-bench`](../perf-bench). Related engine work:
[VALINOR_ALL_MODELS_2027-01-01.md](VALINOR_ALL_MODELS_2027-01-01.md).

## Key takeaways

- **The old Hy4-Flash SQ-64 Strata entry was replaced by Hy4.1-flash
  CHiPS-Abliterated IQ2_CH on Valinor v1.1.10 with DFly2.1 speculative
  decoding.** The new entry is `hy4.1-flash-valinor`; the router matrix variable
  `hy4` points to it.
- **The downloaded AngelSlim-based Engram shard uses F8_E4M3, which Valinor
  v1.1.10 cannot load.** The original shard was converted to Q4_0 (33.1 GiB,
  the same Engram footprint as the Valinor-recommended Xylolabs IQ2_M build).
  The CHiPS-Abliterated IQ2_CH backbone is unchanged; SHA-256 was verified
  before conversion.
- **DFly2.1 drafter had to be converted for Valinor.** The public
  `dfly-Hy4.1-flash-Q8_0.gguf` uses upstream `hy_v4_next_dfly`; Valinor expects
  `dflash` with `dflash.kind=dfly2`. The official safetensors shard was
  converted with `scripts/convert_hy41_dfly21_to_gguf.py`, then quantized to
  Q4_0 (463 MiB).
- **Single Gigabyte RX 9070 XT (HIP1, PCIe x16) is much faster than TP=2 on
  this mixed-PCIe pair.** Production through llama-swap on one Gigabyte card:
  **902.0 tok/s prefill** and **19.85 tok/s decode**; standalone single-GPU:
  **894.7 tok/s prefill** and **23.18 tok/s decode**. TP=2 measured only
  343.7 prefill / 16.3 decode in production (264.1 / 20.65 standalone), so the
  production entry now pins `HIP_VISIBLE_DEVICES=1` and runs on the Gigabyte
  card only.
- **Old Strata baseline**: **303.9 tok/s prefill** and **16.6 tok/s median
  decode** (reps 10.9 / 22.3 tok/s, 68.7% spread; Strata did not expose draft
  counters). Single-GPU Valinor is **+197% prefill** and **+20% decode** over
  that Strata baseline in production.
- **The old 121 GiB Hy4-Flash Strata weights and `strata-hy4-sq64.json` were
  deleted.** Storage free space after cleanup: **388 GiB**.

## 1. Files and model hashes

Downloaded from
[Kujirachan/Hy4.1-flash-CHiPS-Abliterated-GGUF](https://huggingface.co/Kujirachan/Hy4.1-flash-CHiPS-Abliterated-GGUF):

| File | Size (bytes) | SHA-256 |
|---|---:|---|
| `Hy4.1-flash-CHiPS-Abliterated-IQ2_CH-00001-of-00002.gguf` | 62,736,392,224 | `2ebec82613d277bc33ec9117fd2147df0662c29f28632fec0551b7f1a1783a67` |
| `Hy4.1-flash-CHiPS-Abliterated-IQ2_CH-00002-of-00002.gguf` (original F8_E4M3 Engram) | 63,360,616,128 | `653156720fd560fea0f2c9b9cd5d25bef4b6946008d8624709e88bd3ad693ae3` |

Final on-disk files in
`/media/timoti/Storage/lmstudio/models/hy41-flash-chips-abliterated/`:

| File | Size | Purpose |
|---|---:|---|
| `Hy4.1-flash-CHiPS-Abliterated-IQ2_CH-00001-of-00002.gguf` | 59 GiB | Backbone (IQ2_CH, CHiPS-Abliterated) |
| `Hy4.1-flash-CHiPS-Abliterated-IQ2_CH-00002-of-00002.gguf` | 34 GiB | Engram PLE converted F8_E4M3 -> Q4_0 |
| `dfly-Hy4.1-valinor-q4_0.gguf` | 463 MiB | DFly2.1 drafter converted from official safetensors, Q4_0 |
| `mmproj-Hy4.1-flash-Q8_0.gguf` | 749 MiB | Vision projector (kept, not wired into the entry) |

The original F8 shard and intermediate Q8 shard were removed after the Q4
conversion was verified; the old `Hy4-Flash-Strata` directory was removed.

## 2. Benchmark protocol

`perf-bench` `tests/engine-update.json`: cold prefill with a front
cache-busting nonce, 512 generated tokens, 2 reps, warm decode, median reported,
server `timings` used when available.

- Strata baseline and production Valinor were measured through llama-swap on
  port 8080.
- Standalone Valinor experiments ran on port 5812 with `--valinor-auto on`,
  `-c 131072`, `--cache-ram 0`, `HIP_VISIBLE_DEVICES=0,1`, and DFly2.1 Q4_0
  unless noted.
- The host had a Steam game running during the session; this likely explains
  part of the run-to-run spread and the gap between standalone and production
  decode.

## 3. Results

| Configuration | Prompt tokens | Prefill tok/s | Decode tok/s | Draft acc | Notes |
|---|---:|---:|---:|---:|---|
| Strata hy4 0.1.95, Hy4-Flash SQ-64 + Engram-Q8 | 3649 | 303.9 | 16.6 | n/a | 2 reps, 68.7% decode spread (10.9 / 22.3) |
| Valinor, Q8 Engram + BF16 drafter, PLE disk | 5242 | 289.1 | 13.54 | 0.3849 | Q8 Engram 62.6 GiB does not fit page cache |
| Valinor, Q4 Engram + BF16 drafter, PLE disk | 5239 | 227.1 | 21.11 | 0.5382 | prefill spread 57.6% (161.6 / 292.5, cold page cache) |
| Valinor, Q4 Engram + BF16 drafter, HIP 1,0 | 5240 | 183.3 | 16.07 | 0.3847 | Gigabyte rank 0, Sapphire rank 1; worse |
| Valinor, Q4 Engram + BF16 drafter, PLE RAM=1 | 5241 | 279.3 | 19.69 | 0.4298 | only 4.4 GiB RAM left; not adopted |
| Valinor, Q4 Engram + Q4 drafter, PLE disk | 5238 | 264.1 | 20.65 | 0.4232 | adopted profile |
| Valinor, Q4 Engram + Q4 drafter, P2P off | 5241 | 260.8 | 18.79 | 0.3682 | worse |
| Valinor, Q4 Engram + Q4 drafter, single Gigabyte GPU | 5242 | 894.7 | 23.18 | 0.5198 | best standalone; `HIP_VISIBLE_DEVICES=1` |
| Valinor production TP=2 via llama-swap | 3634 | 343.7 | 16.3 | 0.2949 | previous two-GPU entry |
| **Valinor production single Gigabyte via llama-swap** | **3637** | **902.0** | **19.85** | **0.4245** | **adopted entry**, spread 4.5% / 2.4% |

Tags in `perf-bench/results/runs.csv`:
`hy4-flash-strata-baseline`, `hy4.1-flash-valinor-q8engram-bf16dfly`,
`hy4.1-flash-valinor-q4engram-bf16dfly`,
`hy4.1-flash-valinor-q4engram-bf16dfly-gb0`,
`hy4.1-flash-valinor-q4engram-bf16dfly-pleram`,
`hy4.1-flash-valinor-q4engram-q4dfly`,
`hy4.1-flash-valinor-q4engram-q4dfly-nop2p`,
`hy4.1-flash-valinor-prod`, `hy4.1-flash-valinor-q4engram-q4dfly-1xgigabyte`,
`hy4.1-flash-valinor-prod-1xgigabyte`.

## 4. Why Q4 Engram was needed

The Valinor binary uses GGML type 43 for `IQ3_K`, while the AngelSlim-based
Hy4.1 CHiPS-Abliterated shard stores the Engram table as F8_E4M3 (one byte per
element, shape `[96, 660006416]`). Loading it directly failed in Valinor with:

```text
gguf_init_from_reader: tensor 'per_layer_token_embd.weight' of type 43 (iq3_k)
has 96 elements per row, not a multiple of block size (256)
```

Converting the Engram table to Q8_0 worked but produced a 62.6 GiB PLE table,
which cannot be kept in the 94 GiB host RAM alongside the 48 GiB of experts and
slowed decode to 13.5 tok/s. Converting to Q4_0 produced the same 33.1 GiB
Engram footprint as Xylolabs IQ2_M and raised standalone decode to ~21 tok/s.

The conversion scripts used on the server were:
- `/tmp/convert_f8_engram_q4.py` (F8_E4M3 -> Q4_0, 8 workers, ~190 s);
- `/tmp/convert_hy41_dfly21_to_gguf.py` (official DFly2.1 safetensors -> Valinor GGUF);
- `/tmp/quantize_dfly_q4.py` (BF16 drafter -> Q4_0, 463 MiB).

## 5. Production entry

`/home/timoti/llama-swap/config.yml` backup before the final single-GPU change:
`config.yml.bak-hy41-single-gpu-20270102-211116` (earlier two-GPU backup:
`config.yml.bak-hy41-valinor-20270102-210044`).

```yaml
  hy4.1-flash-valinor:
    name: hy4.1-flash-valinor
    capabilities:
      context: 131072
      tools: true
    cmd: >-
      /media/timoti/Data/repos/Valinor/llama-server
      --valinor-auto on
      -m /media/timoti/Storage/lmstudio/models/hy41-flash-chips-abliterated/Hy4.1-flash-CHiPS-Abliterated-IQ2_CH-00001-of-00002.gguf
      -md /media/timoti/Storage/lmstudio/models/hy41-flash-chips-abliterated/dfly-Hy4.1-valinor-q4_0.gguf
      -c 131072
      --cache-ram 0
      --reasoning-effort low
      --reasoning-budget 4096
      --temp 1.0
      --top-p 0.95
      --min-p 0.05
      --host 0.0.0.0
      --port ${PORT}
    env:
    - CUDA_VISIBLE_DEVICES=
    - HIP_VISIBLE_DEVICES=1
    - LD_LIBRARY_PATH=/media/timoti/Data/repos/Valinor:/opt/rocm/lib:/opt/rocm/core-10.2/lib/llvm/lib
    ttl: 1800
```

Autopilot resolves single-GPU (`ROCm0` = Gigabyte), `host=PIN_ALL`, `ple=disk`,
4096 batch, q8_0 KV, DFly2.1 with `LLAMA_DFLY_ADAPT=1`. The router matrix variable `hy4` now points
to `hy4.1-flash-valinor`. The model was smoke-tested through llama-swap with a
chat completion and with the production `engine-update` benchmark; model lists
were refreshed with the `refresh-models` skill.
