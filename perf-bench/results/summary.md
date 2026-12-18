| test | phase | depth | metric | - | fake-model | - | inkling | rdna-10.2-vmm | /media/timoti/Storage/lmstudio/models/RentedNoodle/Qwen3.8-27B-GSQ-RCO-IQ3_XXS-Uncensored/Qwen3.8-27B-GSQ-RCO-IQ3_XXS-Uncensored-MTP.gguf | rdna-10.2-force-cublas | /media/timoti/Storage/lmstudio/models/RentedNoodle/Qwen3.8-27B-GSQ-RCO-IQ3_XXS-Uncensored/Qwen3.8-27B-GSQ-RCO-IQ3_XXS-Uncensored-MTP.gguf |
|---|---|---|---|---|---|---|---|
| decode/tg | decode | 1024 | decode_tps |  |  | 78.6 ⚠ | 0.0 |
| decode/tg | decode | 8192 | decode_tps |  | 54.7 ⚠ | 73.2 | 0.0 |
| decode/tg | decode | 32768 | decode_tps |  | 53.1 | 82.3 ⚠ | 0.0 |
| decode/tg | decode | 65536 | decode_tps |  | **51.4** |  |  |
| decode/tg | decode | 131072 | decode_tps |  | 47.0 |  |  |
| health/ping | health | 0 | health_ok | **1.0** |  | **1.0** | **1.0** |
| prefill/pp | prefill | 351 | prefill_tps |  |  | **832.7** |  |
| prefill/pp | prefill | 352 | prefill_tps |  |  | **841.4** |  |
| prefill/pp | prefill | 382 | prefill_tps |  |  | **266.0** | 261.3 |
| prefill/pp | prefill | 512 | prefill_tps |  |  |  | **0.0** |
| prefill/pp | prefill | 1349 | prefill_tps |  |  | **991.1** |  |
| prefill/pp | prefill | 1351 | prefill_tps |  |  | 973.6 |  |
| prefill/pp | prefill | 2048 | prefill_tps |  |  |  | **0.0** |
| prefill/pp | prefill | 5350 | prefill_tps |  |  | **1030.2** |  |
| prefill/pp | prefill | 5351 | prefill_tps |  |  | 1027.0 |  |
| prefill/pp | prefill | 8192 | prefill_tps |  |  |  | **0.0** |
| spec-decode/spec | decode-warm | 0 | decode_tps |  |  |  | **0.0** |
| spec-decode/spec | decode-warm | 0 | mtp_acc |  |  |  | **0.0** |
| spec-decode/spec | decode-warm | 9235 | decode_tps |  |  | **79.6** |  |
| spec-decode/spec | decode-warm | 9235 | mtp_acc |  |  | **0.7** |  |
| spec-decode/spec | decode-warm | 9444 | decode_tps |  | **33.0** |  |  |
| spec-decode/spec | decode-warm | 9444 | mtp_acc |  | **0.0** |  |  |
| spec-decode/spec | decode-warm | 9448 | decode_tps |  | **56.4** |  |  |
| spec-decode/spec | decode-warm | 9448 | mtp_acc |  | **0.0** |  |  |
| spec-decode/spec | prefill-cold | 0 | prefill_tps |  |  |  | **0.0** |
| spec-decode/spec | prefill-cold | 9235 | prefill_tps |  |  | **1007.1** |  |
| spec-decode/spec | prefill-cold | 9444 | prefill_tps |  | **671.4** |  |  |
| spec-decode/spec | prefill-cold | 9448 | prefill_tps |  | **1154.6** |  |  |

`⚠` - spread over 10% between repetitions: raise `--reps`, or look for
contention from another workload before trusting the number.
