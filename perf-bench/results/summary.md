| test | phase | depth | metric | engine-before-20261229 | engine-after-20261229 | engine-after-20261229-fix | engine-after-20261229-fix2 | engine-after-polystrata | engine-after-polystrata-tuned | poly-qwen4-clean | poly-qwen4-gigabyte | poly-qwen4-gigabyte-2 | poly-nemo-gigabyte | poly-nemo-gigabyte-2 | poly-qwen4-optbuild | poly-nemo-optbuild | rollback-strata-20261229 | rollback-strata-20261229-2 | mistral-baseline-strata-dmtp5 | mistral-valinor-mxfp4-auto-200k-nodraft | mistral-valinor-mxfp4-auto-200k-dflashq8 | mistral-valinor-mxfp4-auto-r256s128-200k-nodraft | mistral-valinor-mxfp4-arena0-r256s128-200k-nodraft | mistral-valinor-iq3xxs-dflashq8-auto-200k | mistral-valinor-iq3xxs-auto-200k-nodraft | mistral-valinor-iq3xxs-auto-b8k-200k-nodraft | mistral-valinor-iq3xxs-auto-b16k-200k-nodraft | mistral-valinor-iq3xxs-b16k-r256-200k-nodraft | mistral-valinor-iq3xxs-dflashq8-b16k-conf0 | mistral-valinor-iq3xxs-mtp-b2k-200k | mistral-valinor-iq3xxs-mtp-b8k-200k | mistral-valinor-iq3xxs-mtp-b16k-200k | mistral5-valinor-iq3xxs-mtp-b16k-200k-prod |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| engine-update-cpu/spec | decode-warm | 2489 | decode_tps | **4.9** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update-cpu/spec | decode-warm | 2489 | mtp_acc | **0.4** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update-cpu/spec | decode-warm | 2490 | decode_tps |  | **7.9** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update-cpu/spec | decode-warm | 2490 | mtp_acc |  | **0.7** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update-cpu/spec | prefill-cold | 2489 | prefill_tps | **41.9** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update-cpu/spec | prefill-cold | 2490 | prefill_tps |  | **43.1** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 0 | decode_tps |  | **0.0** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 0 | mtp_acc |  | **0.0** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3576 | decode_tps |  |  |  |  |  |  |  |  |  | **74.5** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3576 | mtp_acc |  |  |  |  |  |  |  |  |  | **0.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3577 | decode_tps |  |  |  |  | **48.1** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3577 | mtp_acc |  |  |  |  | **0.4** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3579 | decode_tps |  |  | 60.8 |  |  |  |  |  |  |  | **74.2** |  | 39.1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3579 | mtp_acc |  |  | 0.5 |  |  |  |  |  |  |  | **0.8** |  | 0.3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3581 | decode_tps |  |  |  |  |  | **55.1** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3581 | mtp_acc |  |  |  |  |  | **0.4** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3586 | decode_tps |  |  |  |  |  |  |  |  |  |  |  |  |  | **69.5** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3586 | mtp_acc |  |  |  |  |  |  |  |  |  |  |  |  |  | **0.0** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3588 | decode_tps |  | **69.5** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3588 | mtp_acc |  | **0.0** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3589 | decode_tps | 60.2 |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **79.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3589 | mtp_acc | 0.0 |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **0.5** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3591 | decode_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **103.7** |
| engine-update/spec | decode-warm | 3591 | mtp_acc |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **0.5** |
| engine-update/spec | decode-warm | 3650 | decode_tps | **22.1** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3650 | mtp_acc | **0.0** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3651 | decode_tps |  | **24.1** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3651 | mtp_acc |  | **0.0** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3652 | decode_tps |  |  |  |  | **25.0** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3652 | mtp_acc |  |  |  |  | **0.0** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3979 | decode_tps |  | **94.0** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3979 | mtp_acc |  | **0.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3980 | decode_tps |  | **106.2** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3980 | mtp_acc |  | **0.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3988 | decode_tps |  | **78.3** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3988 | mtp_acc |  | **0.7** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3990 | decode_tps |  | **152.6** |  |  |  |  | 84.2 |  |  |  |  |  |  | 144.9 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3990 | mtp_acc |  | 0.6 |  |  |  |  | **0.8** |  |  |  |  |  |  | 0.6 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3991 | decode_tps |  |  |  |  |  |  |  | 94.2 |  |  |  | **106.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3991 | mtp_acc |  |  |  |  |  |  |  | 0.7 |  |  |  | **0.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3992 | decode_tps |  |  | 87.6 | 146.8 |  |  |  |  |  |  |  |  |  |  | **151.1** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3992 | mtp_acc |  |  | **0.8** | 0.7 |  |  |  |  |  |  |  |  |  |  | 0.7 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3993 | decode_tps |  |  |  |  | 82.1 |  |  |  | **94.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 3993 | mtp_acc |  |  |  |  | 0.7 |  |  |  | **0.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4002 | decode_tps |  | **65.5** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4002 | mtp_acc |  | **0.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4005 | decode_tps |  |  |  |  | **75.7** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4005 | mtp_acc |  |  |  |  | **0.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4006 | decode_tps |  |  | **69.1** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4006 | mtp_acc |  |  | **0.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4007 | decode_tps |  | **79.2** |  | 69.6 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4007 | mtp_acc |  | **0.8** |  | 0.8 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4009 | decode_tps |  |  |  |  | **73.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4009 | mtp_acc |  |  |  |  | **0.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4472 | decode_tps |  | **82.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 4472 | mtp_acc |  | **0.0** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 5155 | decode_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 62.6 |  |  |  |  | **86.5** |  |  |  |  |  |
| engine-update/spec | decode-warm | 5155 | mtp_acc |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **0.0** |  |  |  |  | **0.0** |  |  |  |  |  |
| engine-update/spec | decode-warm | 5156 | decode_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **88.4** |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 5156 | mtp_acc |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **0.0** |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 5157 | decode_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 68.8 |  | 81.6 |  |  |  |  |  |  | **102.7** |  |  |
| engine-update/spec | decode-warm | 5157 | mtp_acc |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0.0 |  | 0.4 |  |  |  |  |  |  | **0.5** |  |  |
| engine-update/spec | decode-warm | 5158 | decode_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 68.4 |  |  |  |  |  |  | **86.4** |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 5158 | mtp_acc |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **0.0** |  |  |  |  |  |  | **0.0** |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 5159 | decode_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 77.7 | **104.6** |  | 104.6 |  |
| engine-update/spec | decode-warm | 5159 | mtp_acc |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 0.4 | **0.5** |  | 0.5 |  |
| engine-update/spec | decode-warm | 5160 | decode_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **64.0** |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 5160 | mtp_acc |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **0.3** |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 5161 | decode_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **85.5** |  |  |  |  |  |  |  |
| engine-update/spec | decode-warm | 5161 | mtp_acc |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **0.0** |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 0 | prefill_tps |  | **0.0** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3576 | prefill_tps |  |  |  |  |  |  |  |  |  | **252.6** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3577 | prefill_tps |  |  |  |  | **210.2** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3579 | prefill_tps |  |  | **1308.3** |  |  |  |  |  |  |  | 372.4 |  | 440.8 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3581 | prefill_tps |  |  |  |  |  | **294.9** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3586 | prefill_tps |  |  |  |  |  |  |  |  |  |  |  |  |  | **2754.3** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3588 | prefill_tps |  | **2769.4** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3589 | prefill_tps | 1381.3 |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **2243.2** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3591 | prefill_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **2889.0** |
| engine-update/spec | prefill-cold | 3650 | prefill_tps | **292.5** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3651 | prefill_tps |  | **316.1** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3652 | prefill_tps |  |  |  |  | **203.2** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3979 | prefill_tps |  | **1280.1** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3980 | prefill_tps |  | **1316.2** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3988 | prefill_tps |  | **306.9** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3990 | prefill_tps |  | **3149.9** |  |  |  |  | 278.0 |  |  |  |  |  |  | 2547.8 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3991 | prefill_tps |  |  |  |  |  |  |  | **2556.4** |  |  |  | 2481.1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3992 | prefill_tps |  |  | 356.6 | **3948.9** |  |  |  |  |  |  |  |  |  |  | 3926.8 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 3993 | prefill_tps |  |  |  |  | 353.1 |  |  |  | **2122.7** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 4002 | prefill_tps |  | **1701.1** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 4005 | prefill_tps |  |  |  |  | **1849.8** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 4006 | prefill_tps |  |  | **1711.6** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 4007 | prefill_tps |  | 1663.5 |  | **1689.2** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 4009 | prefill_tps |  |  |  |  | **2120.9** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 4472 | prefill_tps |  | **3422.6** |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 5155 | prefill_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 2100.1 |  |  |  |  | **3387.7** |  |  |  |  |  |
| engine-update/spec | prefill-cold | 5156 | prefill_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **1269.3** |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 5157 | prefill_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 2172.4 |  | 1564.4 |  |  |  |  |  |  | **3039.7** |  |  |
| engine-update/spec | prefill-cold | 5158 | prefill_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 2171.7 |  |  |  |  |  |  | **3379.2** |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 5159 | prefill_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | 2879.6 | 1706.7 |  | **3043.8** |  |
| engine-update/spec | prefill-cold | 5160 | prefill_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **1993.8** |  |  |  |  |  |  |  |  |  |  |  |  |
| engine-update/spec | prefill-cold | 5161 | prefill_tps |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | **3409.2** |  |  |  |  |  |  |  |

`⚠` - spread over 10% between repetitions: raise `--reps`, or look for
contention from another workload before trusting the number.
