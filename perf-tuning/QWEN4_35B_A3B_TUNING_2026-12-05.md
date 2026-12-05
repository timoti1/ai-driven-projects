# Qwen4-35B-A3B на RDNA4: настройка, движки, параметры

Измерено 2026-12-04/05 на двух-GPU хосте (Gigabyte RX 9070 XT в x16 слоте,
Sapphire RX 9070 в chipset x2 слоте, Ryzen 7 5800, 62 GiB RAM). Сопутствующий
инструментарий: [`../perf-bench`](../perf-bench). Связанные:
[MTP_TUNING_2026-11-03.md](MTP_TUNING_2026-11-03.md) (drafter sweep),
[STRATA_OPTIMIZATION.md](STRATA_OPTIMIZATION.md) (MoE engine notes),
[DENSE_27B_UNIFIED_2026-11-22.md](DENSE_27B_UNIFIED_2026-11-22.md) (engine choice on the
same host).

## Ключевые выводы

- **PolyStrata 0.2.20-poly.10 — победитель для Qwen4-35B-A3B на этом хосте**:
  **+68% decode** (113 vs 67.5 tok/s) над llama.cpp master baseline, prefill на уровне
  (1308 vs 1299 tok/s). Одна GPU (Gigabyte), без конфликта с ассистентом на Sapphire.
- **Llama-swap entry: `qwen4-35b-a3b-ud-polystrata-gigabyte`** (ctx 120k, q8_0 KV,
  kv-whole, expert-profile cache). Alias `qwen4` указывает на него. Старый
  llama.cpp entry сохранён как `qwen4-35b-a3b-ud-q4km-gigabyte` для отката.
- **Dual-GPU PolyStrata даёт prefill, но не decode**: +34% prefill (1745 vs 1299),
  decode без изменений (112.9 vs 113.2, в пределах шума). Decode compute-bound на
  одной карте; layer-splitting не добавляет decode throughput.
- **Expert/KV-residency опции — wash при 120k контексте**: kv-whole vs
  kv-resident 20480 (± vram-reserve) все дают ~110 tok/s decode, ~1250–1300 tok/s
  prefill. MoE expert cache (96–97% hit) доминирует; KV residency и VRAM reserve
  не двигают стрелку.
- **Kindi не подошёл для Qwen4 на этом AMD-боксе**: CPU MoE движок (~13–18 tok/s на
  Qwen3.6 family), Qwen4 требует NVIDIA (CUDA) + Q4_K_M single-file GGUF (32.9 GB),
  которого у нас нет (у нас UD-Q4_K_XL, 2 shard, 36.2 GB).
- **MTP acceptance выше на PolyStrata** (0.75 vs 0.44 на llama.cpp) — его встроенный
  MTP drafter работает эффективнее.

## 1. Test bench

| | |
|---|---|
| Host | two-GPU, Ryzen 7 5800, 62 GiB RAM |
| GPU 1 (HIP1) | Gigabyte RX 9070 XT, PCIe x16, 0B:00.0, 17.1 GiB |
| GPU 0 (HIP0) | Sapphire RX 9070, chipset x2, 06:00.0, 17.1 GiB |
| Model | Qwen4-35B-A3B-UD-IQ4_XS (2 shards, 32.0 GB) — deployed; UD-Q4_K_XL (36.2 GB) — A/B baseline |
| Method | perf-bench `ab.py`, interleaved rounds, 8000-token calibrated prompt, 1024-token generation, 3 reps × 2 rounds, thinking off (`--reasoning-budget 0` on the llama.cpp arm; PolyStrata does not think) |
| Assistant | DFlash2-Sapphire on HIP0; unloaded for the A/B run, reloaded after |

## 2. Результаты A/B движков (2026-12-04)

| Arm | prefill (tok/s) | decode (tok/s) | MTP acc | vs baseline decode | notes |
|---|---|---|---|---|---|
| A-llama-baseline | 1298.8 (±1.4%) | 67.50 (±0.2%) | 0.444 | — | llama.cpp master, MTP n-max 3, ctx 120k, thinking off |
| B-poly-single | 1308.5 (±10.7%) | **113.20** (±5.2%) | 0.747 | **+67.7%** | PolyStrata 0.2.20-poly.10, single GPU (Gigabyte HIP1), ctx 32k |
| C-poly-dual | **1744.8** (±7.8%) | 112.90 (±1.3%) | 0.696 | +67.3% | PolyStrata dual GPU (Gigabyte+Sapphire), layer-split auto, ctx 32k |

Чтение:

- **Decode: PolyStrata выигрывает ~1.68×** (113 vs 67.5 tok/s), стабильно в обоих
  раундах (spread ≤5%).
- **Prefill: single-GPU PolyStrata ≈ baseline** (1308 vs 1299); **dual-GPU
  PolyStrata +34%** (1745 vs 1299).
- **Dual-GPU даёт prefill, не decode** (112.9 vs 113.2, в пределах шума). Decode
  compute-bound на одной карте; splitting layers не добавляет decode throughput.
- **MTP acceptance выше на PolyStrata** (0.75 vs 0.44).

## 3. A/B expert / KV-residency (2026-12-05)

Ссылочный int8-KV конфиг Strata (`strata-iq3xxs-abl.json`) использует
`--kv int8 --kv-resident 20480 --vram-reserve-mib 704 --expert-cache auto`. Для Qwen4
(`qwen4exp`) PolyStrata движок требует `--kv q8_0` — варианты `int8`/`int8k` это для
Gemma 4, движок их отклоняет для этой архитектуры. A/B на ctx 120k (контекст,
который нужен, а не 32k):

| Arm | prefill (tok/s) | decode (tok/s) | MTP acc | config |
|---|---|---|---|---|
| A-kv-whole | 1251.0 (±1.1%) | 109.8 (±1.9%) | 0.729 | `--kv-whole --kv q8_0` (KV резервирует весь 120k в VRAM) |
| B-kv-resident-20480-reserve512 | 1299.7 (±0.1%) | 110.2 (±1.1%) | 0.707 | `--kv-resident 20480 --vram-reserve-mib 512` |
| C-kv-resident-20480-reserve256 | 1284.0 (±3.6%) | 108.7 (±1.6%) | 0.710 | `--kv-resident 20480 --vram-reserve-mib 256` |

Чтение: **все три дают ~110 tok/s decode, ~1250–1300 tok/s prefill — в пределах
шума.** Expert cache (96–97% hit) доминирует; KV residency и VRAM reserve не двигают
стрелку при 120k. Конфиг `--kv-whole` самый простой и достаточно хороший. Контекст
120k влезает в VRAM с q8_0 KV: **16.6/17.1 GiB** при загрузке.

## 4. Движки: статус и параметры

| Движок | Статус Qwen4 | Примечания |
|---|---|---|
| **PolyStrata 0.2.20-poly.10** | **Победитель** | strata engine, HIP gfx1201, embedded MTP (blk.40), expert-profile cache. +68% decode vs llama.cpp. |
| llama.cpp master (HIP gfx1201) | baseline | MTP n-max 3, ctx 120k, q8_0/q4_0 KV, 9 GiB GPU expert cache. 67.5 tok/s decode. |
| Strata 0.2.23 (strata 0.1.70) | reference | int8 KV, kv-resident 20480, vram-reserve 704, expert-cache auto, ctx 150k (Qwen3.8-Flash-Next, не Qwen4). |
| Kindi (ahtx/kindi) | не подошёл для Qwen4 | CPU MoE движок (~13–18 tok/s на Qwen3.6 family); Qwen4 требует NVIDIA + Q4_K_M single file (32.9 GB), которого нет. |

### 4.1 PolyStrata: параметры тюнинга

| Параметр | Значение | Эффект |
|---|---|---|
| `--kv q8_0` | q8_0 | Обязателен для `qwen4exp` (int8/int8k отклоняются) |
| `--kv-whole` | on | KV резервирует весь контекст в VRAM; при 120k = 16.6/17.1 GiB |
| `--kv-resident N` | 20480 | Альтернатива kv-whole; wash при 120k |
| `--vram-reserve-mib N` | 256–512 | Wash при 120k |
| `--expert-profile <file>` | pack | 96–97% cache hit; критичен для decode |
| `--conversation-cache-mib auto` | auto | Авто-размер conversation cache |
| `--max-context 120000` | 120000 | Контекст 120k влезает в VRAM |
| `--gpu 1` | 1 (Gigabyte) | Одна GPU; dual = prefill +34%, decode нет |
| MTP (embedded blk.40) | on | 0.75 acceptance (vs 0.44 llama.cpp) |
| `--no-draft` | off | Выключает MTP; не тестировалось |
| `--drafter dflash2` | off | Опциональный DFlash2 drafter (790 MB); не тестировалось |

### 4.2 llama.cpp: параметры тюнинга

| Параметр | Значение | Эффект |
|---|---|---|
| `--spec-type draft-mtp` | draft-mtp | MTP draft mode |
| `--spec-draft-n-max 3` | 3 | Макс. draft tokens per step |
| `--spec-draft-model <mtp.gguf>` | Q4_K_M | MTP draft model (отдельный файл) |
| `--ctx 120000` | 120000 | Контекст 120k |
| `--kv q8_0` | q8_0 | KV cache quantization |
| `--reasoning-budget 0` | 0 | Thinking off (для бенчмарка) |
| GPU expert cache | 9 GiB | Авто-настройка |

### 4.3 Kindi: параметры (Qwen3.6 family, CPU)

| Параметр | Значение | Эффект |
|---|---|---|
| MTP drafting | on | Встроенный MTP head, draft vocabulary 40960 |
| Expert repack | 21.2 GB | 40 layers repacked into RAM, 8 threads, 12–26 s |
| Decode | 13–18 tok/s | CPU-only, 8 threads |
| Prefill | ~35–38 s / 3277 tokens | ~86–94 tok/s |
| Q4_K_M single file | 32.9 GB | Требуется для Qwen4 (NVIDIA-only) |

## 5. Конфигурации 1/2 GPU

### 5.1 Одна GPU (Gigabyte, HIP1) — по умолчанию

```
--gpu 1
--kv-whole --kv q8_0
--max-context 120000
```

- Decode: 113 tok/s
- Prefill: 1308 tok/s
- VRAM: 16.6/17.1 GiB
- Конфликт с ассистентом: нет (ассистент на Sapphire/HIP0)

### 5.2 Две GPU (Gigabyte + Sapphire, HIP1+HIP0)

```
--gpu 0,1
--kv-whole --kv q8_0
--max-context 120000
```

- Decode: 112.9 tok/s (без изменений)
- Prefill: 1745 tok/s (+34%)
- VRAM: распределено между картами
- Конфликт с ассистентом: **есть** (нужно выгрузить DFlash2-Sapphire)
- Применение: длинные промпты, batch prefill

## 6. Deployed llama-swap config

Победный PolyStrata engine config
(`/home/timoti/qwen4-ab/PolyStrata/terminal/strata-qwen4-llamaswap.json`):

```
--model <Qwen4-35B-A3B-UD-Q4_K_XL shard 1>
--max-context 120000
--expert-profile <pack>/expert-profile.txt
--conversation-cache-mib auto
--kv-whole
--kv q8_0
```

Served by `serve/server.py --engine strata` on the Gigabyte card (HIP1).
Llama-swap stanza:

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

- `checkEndpoint: /props` — PolyStrata server возвращает 200 на `/props` только
  после загрузки движка (реальный readiness signal; `/health` не достаточно).
- `useModelName: qwen4` — переписывает model field запроса в `qwen4` (PolyStrata
  отвечает на любое имя модели).
- Alias `qwen4` указывает на этот entry. Старый llama.cpp entry
  `qwen4-35b-a3b-ud-q4km-gigabyte` сохранён для отката.
- **Требуется рестарт llama-swap для применения** (не работает с `--watch-config`).

## 7. История сессий (2026-12-03/05)

- **2026-12-03** — Работа над llama-swap конфигом: baseline llama.cpp entry для
  Qwen4-35B-A3B (ctx 120k, MTP n-max 3, q8_0/q4_0 KV, 9 GiB expert cache). Kindi
  протестирован на Qwen3.6-35B family (CPU, ~13–18 tok/s, MTP drafting on, 21–28 GB
  repacked into RAM).
- **2026-12-04** — PolyStrata 0.2.20-poly.10 настроен (HIP engine, SHA verified).
  Baseline + PolyStrata single-GPU + dual-GPU бенчмарки. A/B через `ab.py`
  (8k prompt / 1024 gen, 3 reps × 2 rounds, thinking off): PolyStrata выигрывает
  decode +68%, prefill на уровне (single) / +34% (dual). Llama-swap entry создан,
  `qwen4` alias перенаправлен.
- **2026-12-05** — Контекст поднят до 120k (был 32k). KV установлен q8_0 (Strata
  int8 эквивалент для `qwen4exp`). Expert/KV-residency A/B (kv-whole vs kv-resident
  20480 ± reserve): wash. Entry переименован в
  `qwen4-35b-a3b-ud-polystrata-gigabyte`.

## 8. Открытые вопросы

- **Рестарт llama-swap** для применения alias изменения (не работает с
  `--watch-config`).
- **Dual-GPU** — выбор, если long-prompt prefill bottleneck и обе карты свободны;
  иначе single-GPU по умолчанию.
- **Kindi для Qwen4** требует Q4_K_M single-file GGUF (32.9 GB) + NVIDIA;
  пересмотреть, если модель пере-квантизирована.
- Контекст 120k влезает в VRAM с q8_0 KV (16.6/17.1 GiB); если карта станет
  теснее, `--kv q4_0` или `--kv-resident` освобождает VRAM.
- **IQ4_XS vs Q4_K_XL**: A/B завершён (2026-12-05), IQ4_XS на ~4 GB меньше, скорость
  в пределах шума (LOW CONFIDENCE, spread >10%). Deployed: IQ4_XS.
