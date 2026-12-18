# ROCm 10.2 Upgrade — Performance Comparison

Measured 2026-11-29 on ryzen5800 (192.168.1.104), Gigabyte RX 9070 (HIP1, PCIe x16).
All engines tested directly (not through llama-swap).

## Summary

| Engine | Model | ROCm 10.1 (baseline) | ROCm 10.2 (GCC) | ROCm 10.2 (amdclang) |
|---|---|---|---|---|
| **RDNA-boosts** | Qwen3.8-27B IQ3_XXS+MTP (dense) | prefill ~1023 tps, decode ~80 tps | prefill ~1024 tps, decode ~76-84 tps | prefill ~1030 tps, decode ~73-91 tps |
| **Avalon** | Qwen3.8-Flash-Next MoE 125B | prefill ~1266 tps, decode ~55-66 tps | **REGRESSION**: decode ~30 tps, server hangs | — |
| **Strata** | Qwen3.8-Flash-Next MoE (custom) | prefill ~805-2590 tps, decode ~90-100 tps | **REGRESSION**: first prefill 45.98s (vs 2.84s) | — |

## Key Finding

**ROCm 10.2 shows performance regressions for MoE models (Avalon, Strata) but not for the dense model (RDNA-boosts).**

- RDNA-boosts: ROCm 10.2 ≈ ROCm 10.1 (no meaningful difference, both GCC and amdclang)
- Avalon: ROCm 10.2 has a serious regression (decode ~30 tps vs ~55-66 tps baseline, server eventually hangs)
- Strata: ROCm 10.2 has a serious regression (first prefill 45.98s vs 2.84s baseline)

## Recommendation

- **RDNA-boosts**: ROCm 10.2 is fine (no regression), but also no improvement. Either version works.
- **Avalon and Strata**: **Stay on ROCm 10.1** (the 10.2 build shows regressions).

## Flag Exploration (RDNA-boosts, ROCm 10.2)

Systematic testing of runtime and build flags to find the optimal configuration.
All tests on Qwen3.8-27B IQ3_XXS+MTP, ctx 65536, Gigabyte RX 9070.

### Runtime Flags

| Config | Prefill (8192) | Decode (8192) | Spec Decode | MTP Acc | Verdict |
|---|---|---|---|---|---|
| **Baseline** (b=2048, ub=1024, fa=on, spec_n=3, t=8) | ~1023 | ~80 | ~78.8 | ~70% | **Optimal** |
| batch=4096, ubatch=2048 | ~1023 | ~73-143 | ~81.7 | ~74% | Marginal (+4% MTP acc) |
| batch=8192, ubatch=4096 | **OOM** | — | — | — | Not usable |
| flash-attn off | **Can't load** | — | — | — | Not usable (VRAM) |
| spec_n=5 | ~1016 | ~57-71 | ~76 | ~57% | Worse (MTP acc -13%) |
| threads=12 | ~1016 | ~58-84 | ~78.9 | ~70% | Same as t=8 |

### Build Flags

| Build Flag | Prefill (8192) | Decode (8192) | Spec Decode | MTP Acc | Verdict |
|---|---|---|---|---|---|
| **Default** (FORCE_MMQ=OFF, FORCE_CUBLAS=OFF, NO_VMM=ON) | ~1023 | ~80 | ~78.8 | ~70% | **Optimal** |
| FORCE_MMQ=ON | ~1021 | ~73-78 | ~79.5 | ~70% | Same (MMQ already default) |
| FORCE_CUBLAS=ON | **Crash** | — | — | — | Not usable (segfault) |
| NO_VMM=OFF (VMM enabled) | ~1026-1030 | ~66-75 | ~79.6 | ~70% | Same |

### Compiler

| Compiler | Prefill (8192) | Decode (8192) | Spec Decode | MTP Acc | Verdict |
|---|---|---|---|---|---|
| **GCC 13.3.0** | ~1024 | ~76-84 | ~78.8 | ~70% | **Same** |
| amdclang (Clang 24.0.0) | ~1030 | ~73-91 | ~78.8 | ~70% | **Same** |

### Conclusion

**The current configuration is already near-optimal.** No flag combination yields a clear improvement.

- **ROCm version**: 10.1 and 10.2 give the same performance for dense models.
- **Compiler**: GCC and amdclang give the same performance.
- **Runtime flags**: Baseline (batch=2048, ubatch=1024, fa=on, spec_n=3, threads=8) is optimal.
- **Build flags**: Default (FORCE_MMQ=OFF, FORCE_CUBLAS=OFF, NO_VMM=ON) is optimal.

The only marginal improvement is batch=4096/ubatch=2048 (+4% MTP acc), but it's not a clear win and increases VRAM usage.

## Build Details

### RDNA-boosts
- Source: /home/timoti/rdna-boosts-build/llama.cpp-r275/ (commit 4f9c32626)
- ROCm 10.1 build: `build/` (GCC 13.3.0, ROCm 10.1)
- ROCm 10.2 GCC build: `build-rocm-10.2/` (GCC 13.3.0, ROCm 10.2)
- ROCm 10.2 amdclang build: `build-rocm-10.2-amdclang/` (Clang 24.0.0, ROCm 10.2)
- ROCm 10.2 FORCE_MMQ build: `build-rocm-10.2-force-mmq/` (GCC 13.3.0, ROCm 10.2, FORCE_MMQ=ON)
- ROCm 10.2 FORCE_CUBLAS build: `build-rocm-10.2-force-cublas/` (GCC 13.3.0, ROCm 10.2, FORCE_CUBLAS=ON) — crashes
- ROCm 10.2 VMM build: `build-rocm-10.2-vmm/` (GCC 13.3.0, ROCm 10.2, NO_VMM=OFF)
- Options: AMDGPU_TARGETS=gfx1201, GGML_HIP_RCCL=ON, GGML_CUDA_GRAPHS=ON

### Avalon
- Source: /home/timoti/Avalon-new-build/Avalon-latest/ (commit dd02d7d)
- ROCm 10.1 build: `build-dc6169a/` (amdclang, ROCm 10.1)
- ROCm 10.2 build: `build-rocm-10.2/` (amdclang, ROCm 10.2)
- Options: AMDGPU_TARGETS=gfx1201, GGML_HIP_RCCL=OFF, GGML_CUDA_GRAPHS=ON

### Strata
- Source: /media/timoti/Data/repos/Strata/ (commit 4560d0379, v0.2.23)
- ROCm 10.1 build: `build-hip/` (GCC, ROCm 10.1)
- ROCm 10.2 build: `build-hip-10.2/` (Clang 24.0.0, ROCm 10.2)
- Options: CMAKE_HIP_ARCHITECTURES=gfx1201, STRATA_HIP_WMMA=1

## Notes

- RDNA-boosts ctx 150k OOM'd on 17 GB VRAM (model+KV = 15.4 GB). Used ctx 65536 instead.
- Avalon model = 88.3 GB (33 shards), experts in system memory (streaming from disk).
- Strata model = 72.6 GB (2 shards) + 1.5 GB pack + 0.8 GB MTP. Prefill OOM'd at 8192 tok.
- MTP acceptance on synthetic tokens (70-81%) is lower than on real text (94% documented).
- ROCm 7.13 removed (nothing linked to it).
- ROCm 10.1 still in use by the live Sapphire process (PID 1494154, DaisyRose-27B).
