#!/usr/bin/env bash
# Refresh pi agent and Open Code Agent model lists + contexts (ctx-size/parallel)
# and vision/image support (--mmproj in cmd) from the llama-swap server config.
#
# Machines:
#   thinkpad   Windows + WSL — одна машина (SSH: Admin + ключ id_timoti1).
#              Доступен по LAN 192.168.1.2 и через tailscale:
#              MagicDNS-имя "thinkpad" или IP ноды 100.115.170.52.
#   ryzen5800  сервер, корень /home/timoti (SSH: timoti, пароль enter1 как fallback).
#              LAN 192.168.1.104 / tailscale "ryzen5800" / 100.92.217.80.
#
# Независимо от машины запуска скрипт:
#   1. забирает /home/timoti/llama-swap/config.yml (локально на сервере, через SSH на ThinkPad),
#   2. обновляет локально ~/.pi/agent/models.json, ~/.pi/agent/settings.json,
#      ~/.qwen/settings.json, ~/.config/opencode/opencode.json, вычищая модели,
#      которых больше нет в llama-swap (включая per-model overrides в settings),
#   3. копирует эти же файлы на вторую машину:
#        - ryzen5800: в /home/timoti/... одной bash-командой;
#        - thinkpad:  В ОБЕ копии — Windows (C:\Users\Admin\... через Git Bash с
#                     абсолютным путём к bash.exe) и WSL (/home/timoti/... через
#                     wsl.exe). Копирование идёт stdin-пайпом через ssh, т.к.
#                     scp/sftp не работают (WSL sftp subsystem / cmd shell).
# Если вторая машина недоступна — выводит сообщение и аккуратно продолжает.

set -uo pipefail

SKILL_DIR="$(cd "$(dirname "$0")" && pwd)"
# Local harness root: $HOME on Linux/WSL, Windows path form under Git Bash.
ROOT="$HOME"
command -v cygpath >/dev/null 2>&1 && ROOT="$(cygpath -w "$HOME")"
PY="$(command -v python3 || command -v python)"
REMOTE_PASS="enter1"
SWAP_CFG="/home/timoti/llama-swap/config.yml"
# 2026-12-05: default was qwen3.8-27b-IQ3XXS-Uncensored (entry deleted), then briefly
# qwen3.8-27b-IQ3XXS-DFlash2-Sapphire; now the renamed qwen4 entry (assistant model).
DEFAULT_MODEL="${1:-qwen4-35b-a3b-ud}"

SSH_BASE=(ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5)
REMOTE_HOST=""   # resolved by probe_host(); empty if no candidate reachable
HAVE_SSHPASS=0; command -v sshpass >/dev/null 2>&1 && HAVE_SSHPASS=1

ssh_cmd() { "${SSH_BASE[@]}" "$REMOTE_USER@$REMOTE_HOST" "$@" 2>/dev/null; }
# Команда на удалённой машине с вводом из stdin (копирование файлов).
run_remote_stdin() { "${SSH_BASE[@]}" "$REMOTE_USER@$REMOTE_HOST" "$1" 2>/dev/null; }

probe_host() {   # $1 = host candidate; sets REMOTE_HOST; rc=0 if reachable
    local h="$1"
    REMOTE_HOST="$h"
    ssh_cmd "exit 0" && return 0
    if [[ "$HAVE_SSHPASS" == 1 ]]; then
        sshpass -p "$REMOTE_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 \
            "$REMOTE_USER@$REMOTE_HOST" "exit 0" 2>/dev/null && return 0
    fi
    return 1
}

push_remote() {  # $1 = local file, $2 = remote command (читает stdin)
    local f="$1" cmd="$2"
    if run_remote_stdin "$cmd" < "$f"; then return 0; fi
    if [[ "$HAVE_SSHPASS" == 1 ]]; then
        cat "$f" | sshpass -p "$REMOTE_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 \
            "$REMOTE_USER@$REMOTE_HOST" "$cmd" 2>/dev/null && return 0
    fi
    return 1
}

LOCAL_IPS="$(hostname -I 2>/dev/null || true)"

if echo "$LOCAL_IPS" | grep -qw "192.168.1.104"; then
    LOCAL_MACHINE="ryzen5800"
    REMOTE_NAME="thinkpad"
    REMOTE_USER="Admin"
    # MagicDNS tailscale -> LAN -> tailscale IP ноды "thinkpad"
    REMOTE_CANDIDATES=("thinkpad" "192.168.1.2" "100.115.170.52")
    SWAP_SRC="$SWAP_CFG"
else
    LOCAL_MACHINE="thinkpad"
    REMOTE_NAME="ryzen5800"
    REMOTE_USER="timoti"
    REMOTE_CANDIDATES=("ryzen5800" "192.168.1.104" "100.92.217.80")
    SWAP_SRC=""
fi

echo "== Refresh models: локальная машина $LOCAL_MACHINE =="
echo "   Вторая машина: $REMOTE_NAME (${REMOTE_CANDIDATES[*]})"

# Andщем доступный адрес из кандидатов (ключ, затем пароль).
REACHED=0
for h in "${REMOTE_CANDIDATES[@]}"; do
    if probe_host "$h"; then REACHED=1; break; fi
done
[[ "$REACHED" == 1 ]] || REMOTE_HOST=""

SWAP="$(mktemp)"
trap 'rm -f "$SWAP"' EXIT

if [[ -n "$SWAP_SRC" ]]; then
    cp "$SWAP_SRC" "$SWAP"
else
    if ! ssh_cmd "cat $SWAP_CFG" > "$SWAP"; then
        echo "INFO: не удалось загрузить $SWAP_CFG с $REMOTE_NAME по ключу."
        if [[ "$HAVE_SSHPASS" == 1 ]] && \
           sshpass -p "$REMOTE_PASS" ssh -o StrictHostKeyChecking=no -o ConnectTimeout=5 \
               "$REMOTE_USER@$REMOTE_HOST" "cat $SWAP_CFG" > "$SWAP" 2>/dev/null; then
            echo "      Загружено по паролю."
        elif [[ -f "$SWAP_CFG" ]]; then
            echo "      Использую локальную копию $SWAP_CFG."
            cp "$SWAP_CFG" "$SWAP"
        else
            echo "FAIL: нет локального $SWAP_CFG и недоступен $REMOTE_NAME."
            exit 1
        fi
    fi
fi

echo "== Обновление локальных конфигов на $LOCAL_MACHINE =="
# Strata profile JSONs live on the server; let python read them via ssh when not local.
FETCH_ARGS=()
[[ -n "$REMOTE_HOST" ]] && FETCH_ARGS=(--fetch-ssh "$REMOTE_USER@$REMOTE_HOST")
"$PY" "$SKILL_DIR/refresh_models.py" --root "$ROOT" --swap "$SWAP" --default "$DEFAULT_MODEL" "${FETCH_ARGS[@]}"

CONFIG_FILES=(
    "$HOME/.pi/agent/models.json"
    "$HOME/.pi/agent/settings.json"
    "$HOME/.config/opencode/opencode.json"
)

echo "== Распространение конфигов на $REMOTE_NAME =="
if [[ -z "$REMOTE_HOST" ]]; then
    echo "INFO: удалённая машина $REMOTE_NAME недоступна для обновления моделей."
else
    # Для thinkpad нужно узнать Windows-домашний каталог (C:\Users\Admin)
    # и перевести его в Git-Bash форму /c/Users/Admin.
    win_home=""
    if [[ "$REMOTE_NAME" == "thinkpad" ]]; then
        win_home="$(ssh_cmd 'echo %USERPROFILE%' | tr -d '\r\n' || true)"
        [[ "$win_home" =~ ^[A-Za-z]:\\ ]] || win_home='C:\Users\Admin'
    fi
    ok_all=1
    for f in "${CONFIG_FILES[@]}"; do
        [[ -f "$f" ]] || continue
        rel="${f#$HOME/}"
        dir="${rel%/*}"
        if [[ "$REMOTE_NAME" == "thinkpad" ]]; then
            gb_dir="/$(printf '%s' "${win_home:0:1}" | tr 'A-Z' 'a-z')$(printf '%s' "${win_home:2}" | tr '\\' '/')"
            # 1) Windows-копия через Git Bash (в PATH у cmd нет bash — абсолютный путь к exe)
            if ! push_remote "$f" "\"C:\\Program Files\\Git\\bin\\bash.exe\" -c \"mkdir -p '$gb_dir/$dir' && cat > '$gb_dir/$rel'\""; then
                echo "WARN: не удалось скопировать $f в Windows-копию на $REMOTE_NAME."; ok_all=0
            fi
            # 2) WSL-копия через wsl.exe (stdin пробрасывается до bash в WSL)
            if ! push_remote "$f" "wsl.exe -e bash -c \"mkdir -p '/home/timoti/$dir' && cat > '/home/timoti/$rel'\""; then
                echo "WARN: не удалось скопировать $f в WSL-копию на $REMOTE_NAME."; ok_all=0
            fi
        else
            if ! push_remote "$f" "bash -lc \"mkdir -p '/home/timoti/$dir' && cat > '/home/timoti/$rel'\""; then
                echo "WARN: не удалось скопировать $f на $REMOTE_NAME ($REMOTE_HOST)."; ok_all=0
            fi
        fi
    done
    if [[ "$ok_all" == 1 ]]; then
        echo "OK: конфиги pi agent и Open Code Agent обновлены на $REMOTE_NAME."
    fi
fi

echo "== Готово =="
