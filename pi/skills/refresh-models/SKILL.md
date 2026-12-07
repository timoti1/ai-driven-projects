---
name: refresh-models
description: Refresh pi agent and Open Code Agent model lists + contexts (ctx-size/parallel) + vision/image support (mmproj) from the llama-swap server config. Runs on either thinkpad (192.168.1.2) or ryzen5800 (192.168.1.104), updates locally and copies the configs to the other machine. If the other machine is unreachable, prints a message and continues.
---

# Refresh models

```bash
bash <skill_dir>/refresh_models.sh [DEFAULT_MODEL]
```

- `DEFAULT_MODEL` (optional, default `qwen4-35b-a3b-ud`; 2026-12-05: changed from `qwen3.8-27b-IQ3XXS-Uncensored` — entry deleted — and the qwen4 entry was renamed from `qwen4-35b-a3b-ud-polystrata-gigabyte`) is set as the default model in every harness.
- Machines:
  - `thinkpad` — 192.168.1.2 (Windows + WSL — одна машина; корень WSL/Git Bash — `$HOME`, т.е. `/home/timoti` или `C:\Users\Admin`)
  - `ryzen5800` — 192.168.1.104 (сервер, корень `/home/timoti`)
- Запускать можно с любой машины (WSL, сервер, Windows Git Bash): локальный корень = `$HOME`.
- Независимо от машины запуска скрипт:
  1. забирает `/home/timoti/llama-swap/config.yml` (локально на сервере, через SSH на ThinkPad),
  2. обновляет локально `.pi/agent/models.json`, `.pi/agent/settings.json`, `.qwen/settings.json`, `.config/opencode/opencode.json`,
  3. копирует эти же файлы на вторую машину. Аутентификация по `~/.ssh/config`: для thinkpad — пользователь `Admin` + ключ `id_timoti1` (пароль не используется), для ryzen5800 — пользователь `timoti` + пароль `enter1` (fallback). Копирование на thinkpad идёт через `ssh cat > file` (не `scp`), т.к. sftp subsystem в WSL не работает. Fallback по паролю (`sshpass`) работает только там, где `sshpass` установлен; на Windows используется только ключ.
- Harness model lists заменяются списком моделей из llama-swap. Пер-сессии контекст берётся из `capabilities.context` (авторитетное значение, которое сервер реально отдаёт клиентам). Fallback: для Strata-профилей — `--max-context` из strata JSON (уже на сессию, не делится); для llama.cpp — `ctx-size // parallel` из `cmd` (флаг ищется как `--ctx-size N`, `--context N` или `-c N`). Моделей, которых нет в llama-swap (например, gemma), нет в результате.
- Мультимодальность (распознавание картинок): если в `cmd` модели есть `--mmproj <файла>` (или `--mmproj=<файл>`) — модель vision; `--no-mmproj` или отсутствие флага — только текст. Для Strata/PolyStrata профилей visión берётся авторитетно из блока `"vision" { mmproj, ... }` в JSON профиле (на который ссылается `--config` в cmd), т.к. strata cmd не несет флага `--mmproj`. Комментированные строки `#` игнорируются. В harness это: pi — `input: ["text", "image"]`, opencode — `modalities.input: ["text", "image"]`, qwen — `isVision: true`. Значение ставится авторитетно по llama-swap (без mmproj image-флаги снимаются).
- `qwen` (`.qwen/settings.json`) обновляется только локально, на вторую машину не копируется.
- Backups: `<file>.bak-refresh` рядом с каждым файлом.
- Если вторая машина недоступна — выводит сообщение `INFO: удалённая машина ... недоступна для обновления моделей` и аккуратно продолжает работу (не падает).
- Output: `OK`/`FAIL` за локальное обновление, статус распространения на вторую машину, затем таблица моделей (id, контекст, `vision`/`text`). Exit 0 только если локальные проверки прошли (проверка сверяет и контекст, и vision-флаг).

Single-machine variant: `python3 <skill_dir>/refresh_models.py --root <home> --swap <path-to-config.yml> [--default MODEL]`.
