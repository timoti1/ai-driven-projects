# Baseline Performance (ROCm 10.1, Gigabyte RX 9070 = HIP1)

Measured 2026-11-28 on ryzen5800 (192.168.1.104), Gigabyte RX 9070 (HIP1, PCIe x16).
All engines built against ROCm 10.1, tested directly (not through llama-swap).

## RDNA-boosts (Qwen3.8-27B IQ3_XXS + MTP, dense)
- Binary: /home/timoti/rdna-boosts-build/llama.cpp-r275/build/bin/llama-server
- ROCm: 10.1, AMDGPU_TARGETS=gfx1201, GGML_HIP_RCCL=ON
- Config: ctx 65536, batch 2048, ubatch 1024, spec draft-mtp n-max 3
- Port: 5901

| Metric | Value |
|---|---|
| Prefill (8192 tok) | ~1023 tps |
| Decode (depth 8192) | ~80 tps |
| Spec-decode (9230 tok prompt) | prefill 1003 tps, decode 78.8 tps, MTP acc 70% |

## Avalon (Qwen3.8-Flash-Next MoE 125B, IQ3KS)
- Binary: /home/timoti/Avalon-new-build/Avalon-latest/build-dc6169a/bin/llama-server
- ROCm: 10.1, amdclang (Clang 24.0.0), AMDGPU_TARGETS=gfx1201, GGML_CUDA_GRAPHS=ON
- Config: ctx 150000, batch 8192, ubatch 8192, spec draft-mtp n-max 3, experts in system memory
- Port: 5902

| Metric | Value |
|---|---|
| Prefill (8192 tok) | ~1266 tps |
| Decode (depth 8192) | ~55-66 tps |
| Spec-decode (9236 tok prompt) | prefill 704 tps, decode 71.4 tps, MTP acc 80.8% |

## Strata (Qwen3.8-Flash-Next MoE, custom engine)
- Binary: /media/timoti/Data/repos/Strata/engine/strata (via Python server wrapper)
- ROCm: 10.1, CMAKE_HIP_ARCHITECTURES=gfx1201, STRATA_HIP_WMMA=1
- Config: ctx 150000, kv int8, kv-resident 20480, spec 4, MTP, experts in RAM (~40 GB)
- Port: 8095

| Metric | Value |
|---|---|
| Prefill (rep=0, includes warmup) | 805 tps (2234 tok), 1750 tps (9170 tok), 2590 tps (39890 tok) |
| Decode (depth ~9170) | ~92-100 tps |
| Decode (depth ~39890) | ~87-93 tps |
| Decode (depth ~80850) | ~86-95 tps |

## Notes
- RDNA-boosts ctx 150k OOM'd on 17 GB VRAM (model+KV = 15.4 GB, no room for batch activations). Used ctx 65536 instead.
- Avalon model = 88.3 GB (33 shards), experts in system memory (streaming from disk).
- Strata model = 72.6 GB (2 shards) + 1.5 GB pack + 0.8 GB MTP. Prefill OOM'd at 8192 tok (only ~8 GB RAM headroom). Used reduced sizes.
- MTP acceptance on synthetic tokens (70-81%) is lower than on real text (94% documented), which explains lower decode speeds vs. documented values.
