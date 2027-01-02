#!/usr/bin/env bash
# Per-category benchmark runner: one fresh Docker container per bench (10 by default).
# Each launch mounts only its own questions (+ clean task sandboxes) and the shared
# results dir; every pi session starts with a clean context, so no compaction mid-run.
set -euo pipefail

MODEL="${1:?Usage: ./run.sh MODEL [RUN_ID] [NOTE] [SEED]}"   # bare model id or provider/id form; endpoint from env vars below (default: LM Studio)
# OpenRouter example: BENCH_HOST=openrouter.ai BENCH_PORT=443 BENCH_SCHEME=https BENCH_PATH_PREFIX=/api BENCH_API_KEY_ENV=OPENROUTER_API_KEY BENCH_API=openai-completions ./run.sh nvidia/nemotron-3.5-super-vl:free
# OpenCode Console example (personal API key, OpenAI-compatible): BENCH_HOST=opencode.ai BENCH_PORT=443 BENCH_SCHEME=https BENCH_PATH_PREFIX=/inference/openai BENCH_API_KEY_ENV=OPENCODE_API_KEY BENCH_API=openai-completions ./run.sh deepseek-v4.1-flash
RUN_ID="${2:-}"                                       # resolved below (timestamp for new runs; most recent existing run for RESUME)
NOTE="${3:-}"                                          # free text -> meta_<RUN_NAME>.json (Note column of compare/report)
RETRIES="${BENCH_RETRIES:-2}"                           # extra attempts per bench when a model stops early
TOOL_TIMEOUT="${BENCH_TOOL_TIMEOUT:-180}"              # default bash command timeout inside the container (seconds)
SEED="${4-${BENCH_SEED:-1234}}"                       # generation seed -> samplingParams.seed (needs a server that honors seed); default 1234, pass "" to disable
# NOTE on reproducibility: the seed pins the sampling RNG, and a seed-honoring engine then
# reproduces the SAME output for the SAME seed (verified on dense models, e.g. Qwen3.8-27B:
# identical tokens across repeated seeded requests). MoE models (e.g. the Qwen4-35B-A3B bench
# model) are NOT bit-reproducible even with a fixed seed: expert routing + GPU float
# non-determinism (flash-attn, MoE cache overlap) make the same seed drift to different
# answers. For max reproducibility on a MoE model also set BENCH_TEMPERATURE=0 (greedy) and,
# if you control the engine, disable MoE cache overlap / flash-attn. Dense models need only
# the seed. See the seedtest notes in the commit message for the evidence.
BENCH_TEMPERATURE="${BENCH_TEMPERATURE:-}"             # optional: override engine temp (e.g. 0 = greedy for max reproducibility); empty = engine default
if [[ -n "$SEED" && ! "$SEED" =~ ^[0-9]+$ ]]; then echo "!! seed must be an integer, got: $SEED" >&2; exit 1; fi
if [[ ! "$TOOL_TIMEOUT" =~ ^[0-9]+$ || "$TOOL_TIMEOUT" -lt 1 ]]; then echo "!! BENCH_TOOL_TIMEOUT must be a positive integer, got: $TOOL_TIMEOUT" >&2; exit 1; fi
if [[ -n "$BENCH_TEMPERATURE" && ! "$BENCH_TEMPERATURE" =~ ^[0-2][0-9]*([.][0-9]+)?$ ]]; then echo "!! BENCH_TEMPERATURE must be a number 0..2, got: $BENCH_TEMPERATURE" >&2; exit 1; fi

BENCH_DIR="$(cd "$(dirname "$0")" && pwd)"
IMAGE="bench-sandbox"
SAFE_MODEL="${MODEL//\//-}"; SAFE_MODEL="${SAFE_MODEL//:/-}"  # dir/file-safe form (slashes and colons -> dashes)
# RUN_ID resolution: RESUME=1 without an explicit RUN_ID must reuse the most recent
# existing run for this model — defaulting to a fresh timestamp would silently start
# an empty run and redo every bench from scratch (the exact resume bug this guards against).
if [[ -z "$RUN_ID" ]]; then
    if [[ "${RESUME:-0}" == "1" ]]; then
        RUN_ID="$(ls -1dt "$BENCH_DIR/runs/${SAFE_MODEL}"_* 2>/dev/null | head -1 | xargs -r basename 2>/dev/null)"
        RUN_ID="${RUN_ID#${SAFE_MODEL}_}"
        if [[ -z "$RUN_ID" ]]; then
            echo "!! RESUME=1 but no existing runs/${SAFE_MODEL}_* directory found; pass a RUN_ID explicitly" >&2
            exit 1
        fi
        echo "=== RESUME: no RUN_ID given; reusing most recent run: ${SAFE_MODEL}_${RUN_ID} ===" >&2
    else
        RUN_ID="$(date +%Y%m%d-%H%M%S)"               # timestamp by default so parallel campaigns never collide
    fi
fi
RUN_NAME="${SAFE_MODEL}_${RUN_ID}"                     # one run = runs/<RUN_NAME>/ + .stage/<RUN_NAME>/
STAGE="$BENCH_DIR/.stage/$RUN_NAME"                    # per-launch stage (question/task copies); deleted on full success
RUNDIR="$BENCH_DIR/runs/$RUN_NAME"                     # persistent results; mounted as /work in every launch
# keep the console output as history: runs/<RUN_NAME>/run.log. The log is written to
# a file directly (never through a pipe to the caller: when the web server restarts
# its pipe closes and a plain tee would die with SIGPIPE, taking the run with it);
# stdout is mirrored best-effort so the terminal / web live log still sees it.
mkdir -p "$BENCH_DIR/.stage"
LOG_TMP="$BENCH_DIR/.stage/.log-$RUN_NAME.tmp"
: > "$LOG_TMP"
exec 3>&1
exec > "$LOG_TMP" 2>&1
# stdbuf keeps the mirror line-buffered: a pipe-buffered tail would hold the live
# log back by kilobytes and leave the web console silent between preflight lines
stdbuf -oL tail -n +1 -f -s 0.2 "$LOG_TMP" >&3 2>/dev/null &
MIRROR_PID=$!
cleanup_log() {
    [[ -n "${MIRROR_PID:-}" ]] && kill "$MIRROR_PID" 2>/dev/null || true
    [[ -n "${LOG_TMP:-}" && -f "$LOG_TMP" ]] && rm -f "$LOG_TMP" || true
}
trap cleanup_log EXIT

# Inference endpoint. Override via env vars (LMSTUDIO_* kept as aliases):
BENCH_HOST="${BENCH_HOST:-${BENCH_LMSTUDIO_HOST:-ryzen5800}}"      # inference server host
BENCH_PORT="${BENCH_PORT:-${BENCH_LMSTUDIO_PORT:-8080}}"              # inference server port
BENCH_SCHEME="${BENCH_SCHEME:-http}"                                # http or https
BENCH_PATH_PREFIX="${BENCH_PATH_PREFIX:-}"                          # URL prefix before /v1/... (e.g. /api for OpenRouter)
CTX="${BENCH_CTX:-}"                                                # contextWindow for models.json; empty = auto from server context_length
MAX_TOKENS="${BENCH_MAX_TOKENS:-65536}"                             # per-turn output cap; high reasoning needs > the 16k pi default
if [[ ! "$MAX_TOKENS" =~ ^[0-9]+$ || "$MAX_TOKENS" -lt 1024 ]]; then
    echo "!! BENCH_MAX_TOKENS must be an integer >= 1024, got: $MAX_TOKENS" >&2
    exit 1
fi
BENCH_API_KEY_ENV="${BENCH_API_KEY_ENV:-}"                          # env var name holding the API key (e.g. OPENROUTER_API_KEY)
BENCH_API_KEY="${BENCH_API_KEY:-${BENCH_LMSTUDIO_KEY:-lmstudio}}"     # API key literal fallback (prefer BENCH_API_KEY_ENV)
BENCH_API="${BENCH_API:-openai-completions}"                        # pi agent 'api' value: openai-completions | openai-chat

# resolve API key: env var named by BENCH_API_KEY_ENV > BENCH_API_KEY literal
KEY="$BENCH_API_KEY"
if [[ -n "$BENCH_API_KEY_ENV" ]]; then
    env_val="${!BENCH_API_KEY_ENV}"
    if [[ -n "$env_val" ]]; then KEY="$env_val"; fi
fi

# Provider id used in pi's models.json. Auto-detected from host when BENCH_PROVIDER
# is not set: openrouter.ai -> "openrouter" (pi finds OPENROUTER_API_KEY in auth.json),
# anything else -> "openai" (OpenAI-compatible endpoint via models.json baseUrl + apiKey).
# Override with BENCH_PROVIDER if you need a different provider label.
if [[ -z "${BENCH_PROVIDER:-}" && "$BENCH_HOST" == *"openrouter"* ]]; then
    PROV="openrouter"
else
    PROV="${BENCH_PROVIDER:-openai}"
fi
MID="$MODEL"
# Full model id stays as given (e.g. "nvidia/nemotron-3.5-lightning:free" for OpenRouter).
# Bare name keeps PROV as auto-detected; no provider splitting is done automatically.

# BENCH_ORDER="terminal,gsm8k" runs only those benches; unset = the full order below
if [[ -n "${BENCH_ORDER:-}" ]]; then
    IFS=',' read -r -a ORDER <<< "$BENCH_ORDER"
else
    ORDER=(mmlu gsm8k arc hellaswag math winogrande bbh mmlu_pro supergpqa gpqa aime humaneval terminal terminal_hard classeval polyglot)  # INSTRUCTIONS.md order, one container per entry
fi

# --- preflight --------------------------------------------------------------------------
BASE_URL="${BENCH_SCHEME}://${BENCH_HOST}:${BENCH_PORT}${BENCH_PATH_PREFIX}/v1"
# Containers sit behind Docker DNS, which can resolve a local/Tailscale name to loopback.
# Pass the host's real IPv4 for private/CGNAT hostnames so the container reaches the same endpoint.
BENCH_IP="$(getent ahostsv4 "$BENCH_HOST" 2>/dev/null | awk 'NR==1 {print $1}')"
CONTAINER_HOST_ARGS=()
if [[ -n "$BENCH_IP" && "$BENCH_IP" =~ ^(10\.|127\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.|100\.(6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])\.) ]]; then
    CONTAINER_HOST_ARGS=(--add-host "$BENCH_HOST:$BENCH_IP")
    echo "=== container endpoint: $BENCH_HOST -> $BENCH_IP ===" >&2
fi
MODELS_URL="${BASE_URL}/models"
MODELS_JSON=$(curl -fsS --max-time 5 -H "Authorization: Bearer $KEY" "$MODELS_URL") || {
    echo "!! cannot reach inference server at $MODELS_URL (set BENCH_HOST/PORT/SCHEME/PATH_PREFIX if different)" >&2
    exit 1
}
# exact model id must exist on the server, or every container dies with a 404
# (feed JSON via stdin to avoid argument-list-too-long on huge model catalogs like OpenRouter)
model_listed="$(printf '%s' "$MODELS_JSON" | python3 -c 'import json,sys; data=json.load(sys.stdin); print(1 if any(m.get("id")==sys.argv[1] for m in data["data"]) else 0)' "$MID")"
if [[ "$model_listed" != "1" ]]; then
    # llama-swap hides aliases from /v1/models; accept an alias resolvable in its config
    alias_ok=0
    if [[ "$BENCH_SCHEME" == "http" && -z "$BENCH_PATH_PREFIX" ]] && command -v sshpass >/dev/null; then
        TARGET_P="${BENCH_SSH_TARGET:-timoti@$BENCH_HOST}"
        PASS_P="${BENCH_SSH_PASS:-enter1}"
        CFG_P="${BENCH_SWAP_CONFIG:-\$HOME/llama-swap/config.yml}"
        ALIAS_PARAMS="$(sshpass -p "$PASS_P" ssh -T -o StrictHostKeyChecking=no -o ConnectTimeout=8 \
            "$TARGET_P" "python3 - '$MID' \"$CFG_P\"" < "$BENCH_DIR/bin/_model_params.py" 2>/dev/null | tr -d '\r' | tail -n1 || true)"
        if [[ -n "$ALIAS_PARAMS" ]]; then alias_ok=1; fi
    fi
    if [[ "$alias_ok" != "1" ]]; then
        echo "!! model '$MID' not found on $BENCH_HOST:$BENCH_PORT. Available:" >&2
        printf '%s' "$MODELS_JSON" | python3 -c 'import json,sys; data=json.load(sys.stdin); [print("   ", m["id"]) for m in sorted(data["data"], key=lambda m: m["id"])]' >&2
        exit 1
    fi
    echo "=== model alias '$MID' resolved from llama-swap config ===" >&2
fi
# RESUME keeps the original run's context window when none was given explicitly; otherwise
# an old run can be refused just because the server's current context differs from its manifest.
if [[ -z "$CTX" && "${RESUME:-0}" == "1" && -f "$RUNDIR/run_meta.json" ]]; then
    CTX="$(python3 - "$RUNDIR/run_meta.json" <<'PY'
import json, sys
try:
    print(json.load(open(sys.argv[1])).get("context_size") or "")
except Exception:
    print("")
PY
)"
    [[ -n "$CTX" ]] && echo "=== RESUME: using saved context window CTX=$CTX ===" >&2 || CTX=""
fi
# auto-derive the real engine context window (llama-swap reports context_length per model;
# a too-large CTX causes overflow-compactions mid-session which corrupt batch bookkeeping)
if [[ -z "$CTX" ]]; then
    CTX="$(printf '%s' "$MODELS_JSON" | python3 -c 'import json,sys
ms=[m for m in json.load(sys.stdin)["data"] if m.get("id")==sys.argv[1]]
print(ms[0].get("context_length") or ms[0].get("context_window") or "")' "$MID")"
    if [[ -z "$CTX" ]]; then
        echo "!! server does not report context_length for '$MID'; set BENCH_CTX=<ctx size> explicitly (or pass BENCH_CTX=8192 etc)" >&2
        CTX=""
    else
        echo "=== context window: CTX=$CTX auto-detected from server for $MID (override with BENCH_CTX) ===" >&2
    fi
fi

# resolve the GGUF file this model id actually loads: server config.yml is the only
# place with paths (/v1/models hides them; engine-wrapper models resolve via their engine JSON).
MODEL_FILE=""
PARAMS_JSON=""
# GGUF lookup only applies to local llama-swap endpoints; skip for remote (OpenRouter etc.)
if [[ "${BENCH_SKIP_FILE_LOOKUP:-0}" != "1" ]] && command -v sshpass >/dev/null \
    && [[ "$BENCH_SCHEME" == "http" && -z "$BENCH_PATH_PREFIX" ]]; then
    SSH_TARGET="${BENCH_SSH_TARGET:-timoti@$BENCH_HOST}"
    SSH_PASS="${BENCH_SSH_PASS:-enter1}"
    CFG_RMT="${BENCH_SWAP_CONFIG:-\$HOME/llama-swap/config.yml}"
    MODEL_FILE="$(sshpass -p "$SSH_PASS" ssh -T -o StrictHostKeyChecking=no -o ConnectTimeout=8 \
        "$SSH_TARGET" "python3 - '$MID' \"$CFG_RMT\"" < "$BENCH_DIR/bin/_model_file.py" 2>/dev/null | tr -d '\r' | tail -n1 || true)"
    # launch parameters of this model (kv cache, draft/MTP, reasoning, sampling)
    PARAMS_JSON="$(sshpass -p "$SSH_PASS" ssh -T -o StrictHostKeyChecking=no -o ConnectTimeout=8 \
        "$SSH_TARGET" "python3 - '$MID' \"$CFG_RMT\"" < "$BENCH_DIR/bin/_model_params.py" 2>/dev/null | tr -d '\r' | tail -n1 || true)"
fi
if [[ -n "$MODEL_FILE" ]]; then
    echo "=== model file: $MODEL_FILE (auto-resolved from llama-swap config) ===" >&2
else
    echo "!! model file not auto-resolved (no sshpass / unreachable ssh; set BENCH_SSH_TARGET/BENCH_SSH_PASS or BENCH_SKIP_FILE_LOOKUP=1); reports fall back to model_files.json" >&2
fi

# --- per-run scaffolding ------------------------------------------------------------------
mkdir -p "$RUNDIR"
# copy, never rename, the preflight temp: on a 9p mount (WSL /mnt/d) renaming a
# file the mirror tail still holds open leaves a broken entry behind
if [[ -f "$RUNDIR/run.log" ]]; then          # resume: keep the earlier log, append
    cat "$LOG_TMP" >> "$RUNDIR/run.log"
else
    cat "$LOG_TMP" > "$RUNDIR/run.log"
fi
exec >> "$RUNDIR/run.log" 2>&1
kill "$MIRROR_PID" 2>/dev/null || true
rm -f "$LOG_TMP"
LOG_TMP=""
stdbuf -oL tail -n 0 -f -s 0.2 "$RUNDIR/run.log" >&3 2>/dev/null &
MIRROR_PID=$!

# --- run identity guard -------------------------------------------------------------------
# runs/<RUN_NAME>/answers.json is bind-mounted as /work/answers.json and every container is told
# those answers are LOCKED.  Reusing a RUN_ID therefore silently re-uses an older attempt's
# answers: a fresh model id that was re-pointed at different weights (e.g. qwen4-35b-a3b moved
# from UD-IQ4_XS to IQ3_XXS) would be scored on the old model's answers, and the run would look
# "already complete" in a couple of seconds.  Guard: a run with recorded answers can only be
# continued with RESUME=1 AND the same target (model file / context / seed).
RUN_MANIFEST="$RUNDIR/run_meta.json"
answers_total() {  # total recorded answers across all benches (0 when none)
    python3 - "$RUNDIR/answers.json" <<'PY'
import json, os, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception:
    print(0); raise SystemExit
print(sum(len(v) for v in d.values() if isinstance(v, (dict, list))))
PY
}
manifest_diff() {  # prints the fields that differ from the current target, nothing when they match
    python3 - "$RUN_MANIFEST" "$SAFE_MODEL" "${MODEL_FILE:-}" "${CTX:-}" "${SEED:-}" <<'PY'
import json, os, sys
path, model, mfile, ctx, seed = sys.argv[1:6]
now = {"model": model, "model_file": mfile, "context_size": ctx, "seed": seed}
if not os.path.exists(path):
    print("  saved: (no run_meta.json - this run was started before the guard existed)")
    print("  now:   " + json.dumps(now, ensure_ascii=False))
    raise SystemExit
old = json.load(open(path))
diff = [f"  saved: {k}={old.get(k)!r}\n  now:   {k}={now[k]!r}"
        for k in now if str(old.get(k, "")) != str(now[k])]
print("\n".join(diff))
PY
}
N_ANS="$(answers_total)"
if [ "${N_ANS:-0}" -gt 0 ]; then
    DIFF="$(manifest_diff)"
    if [ -n "$DIFF" ]; then
        echo "!! runs/$RUN_NAME already holds $N_ANS locked answers, recorded for a DIFFERENT target:" >&2
        printf '%s\n' "$DIFF" >&2
        cat >&2 <<EOF
!! Refusing to start: the containers treat those answers as LOCKED, so this run would score a
   mix of two models and report the old attempt's numbers in seconds.  Do one of:
     ./run.sh $MODEL <new-run-id>              # fresh run (recommended)
     rm -rf runs/$RUN_NAME .stage/$RUN_NAME    # discard the old attempt, reuse this run id
   (RESUME=1 does not override this: it only continues a run whose target is unchanged.)
EOF
        exit 2
    fi
    if [[ "${RESUME:-0}" != "1" ]]; then
        cat >&2 <<EOF
!! runs/$RUN_NAME already holds $N_ANS answers from an earlier attempt of this same target.
   Containers would treat them as LOCKED and only fill the gaps.  Do one of:
     RESUME=1 ./run.sh $MODEL $RUN_ID          # continue that attempt
     ./run.sh $MODEL <new-run-id>              # fresh run (recommended for a re-measure)
     rm -rf runs/$RUN_NAME .stage/$RUN_NAME    # discard it, reuse this run id
EOF
        exit 2
    fi
    echo "=== RESUME: $N_ANS answers already in runs/$RUN_NAME, target matches (${MODEL_FILE:-$MODEL}, ctx ${CTX:-auto}, seed ${SEED:-none}) ===" >&2
else
    python3 - "$RUN_MANIFEST" "$SAFE_MODEL" "${MODEL_FILE:-}" "${CTX:-}" "${SEED:-}" "$BENCH_HOST:$BENCH_PORT" "${BENCH_ORDER:-}" <<'PY'
import datetime, json, sys
path, model, mfile, ctx, seed, endpoint, order = sys.argv[1:8]
json.dump({"model": model, "model_file": mfile, "context_size": ctx, "seed": seed,
           "endpoint": endpoint, "benches": order,
           "created": datetime.datetime.now().isoformat(timespec="seconds")},
          open(path, "w"), indent=1)
print(f"=== run target: {model} | {mfile or '-'} | ctx {ctx or 'auto'} | seed {seed or 'none'} | {endpoint} ===", file=sys.stderr)
PY
fi

PIHOME="$STAGE/pi"; mkdir -p "$PIHOME/agent/extensions"
cp "$BENCH_DIR/bin/bench_guard.js" "$PIHOME/agent/extensions/bench_guard.js"
# pin generation RNG when a seed was given (pi passes samplingParams through to the OpenAI-compat request)
SAMPLING=""
CTX_JSON="${CTX:+, \"contextWindow\": $CTX}"
MAXTOK_JSON=", \"maxTokens\": $MAX_TOKENS"
# samplingParams: seed (always when set) + optional temperature override. pi merges this
# object into every OpenAI-compat request body, so both reach the engine per-request.
SP=""
[[ -n "$SEED" ]] && SP="\"seed\": $SEED"
if [[ -n "$BENCH_TEMPERATURE" ]]; then
    [[ -n "$SP" ]] && SP="$SP, "
    SP="$SP\"temperature\": $BENCH_TEMPERATURE"
fi
if [[ -n "$SP" ]]; then
    SAMPLING=", \"samplingParams\": { $SP }"
    [[ -n "$SEED" ]] && echo "=== generation seed: $SEED (reproducible sampling; engine must honor 'seed')" >&2
    [[ -n "$BENCH_TEMPERATURE" ]] && echo "=== temperature override: $BENCH_TEMPERATURE (greedy=0 -> max reproducibility)" >&2
fi
cat > "$PIHOME/agent/models.json" <<EOF
{ "providers": { "$PROV": {
    "baseUrl": "$BASE_URL",
    "api": "$BENCH_API",
    "apiKey": "$KEY",
    "models": [ { "id": "$MID"$CTX_JSON$MAXTOK_JSON$SAMPLING } ]
} } }
EOF
# write auth.json so pi finds the provider key inside the container
if [[ -n "${BENCH_API_KEY_ENV:-}" ]]; then
    auth_val="${!BENCH_API_KEY_ENV}"
    if [[ -n "$auth_val" ]]; then
        python3 - "$PIHOME/agent/auth.json" "$PROV" "$auth_val" <<'PYEOF'
import json, os, sys
path, prov, key = sys.argv[1], sys.argv[2], sys.argv[3]
d = {}
if os.path.exists(path):
    try:
        d = json.load(open(path))
    except Exception:
        d = {}
d[prov] = {"type": "api_key", "key": key}
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "w") as f:
    json.dump(d, f, indent=2)
PYEOF
    fi
fi

# run metadata: notes (if given) + the context window this run actually used
mkdir -p "$BENCH_DIR/meta"
if [[ -n "$NOTE" ]]; then
    python3 "$BENCH_DIR/bin/_meta.py" "$BENCH_DIR/meta/meta_$RUN_NAME.json" "notes=$NOTE" "context_size=$CTX"
else
    python3 "$BENCH_DIR/bin/_meta.py" "$BENCH_DIR/meta/meta_$RUN_NAME.json" "context_size=$CTX"
fi
if [[ -n "$SEED" ]]; then python3 "$BENCH_DIR/bin/_meta.py" "$BENCH_DIR/meta/meta_$RUN_NAME.json" "seed=$SEED"; fi
if [[ -n "$BENCH_TEMPERATURE" ]]; then python3 "$BENCH_DIR/bin/_meta.py" "$BENCH_DIR/meta/meta_$RUN_NAME.json" "temperature=$BENCH_TEMPERATURE"; fi
if [[ -n "$MODEL_FILE" ]]; then python3 "$BENCH_DIR/bin/_meta.py" "$BENCH_DIR/meta/meta_$RUN_NAME.json" "model_file=$MODEL_FILE"; fi
if [[ -n "$PARAMS_JSON" ]]; then
    python3 - "$BENCH_DIR/meta/meta_$RUN_NAME.json" "$PARAMS_JSON" <<'PY'
import json, sys
path, raw = sys.argv[1], sys.argv[2]
try:
    params = json.loads(raw)
except ValueError:
    raise SystemExit(0)
if not isinstance(params, dict) or not params:
    raise SystemExit(0)
try:
    meta = json.load(open(path))
except Exception:
    meta = {}
meta["params"] = params
json.dump(meta, open(path, "w"), indent=1)
bits = [("engine", params.get("engine")), ("ctx", params.get("ctx")),
        ("kv", params.get("kv")), ("draft_kv", params.get("draft_kv")),
        ("spec", params.get("spec")), ("draft_tokens", params.get("draft_tokens")),
        ("mtp", params.get("mtp")), ("effort", params.get("reasoning_effort")),
        ("budget", params.get("reasoning_budget"))]
print("=== model params: " + " ".join(f"{k}={v}" for k, v in bits if v not in (None, "")),
      file=sys.stderr)
PY
fi

# --- helpers ------------------------------------------------------------------------------
qcount() { python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1]))))' "$BENCH_DIR/questions/questions_$1.json"; }

done_count() {  # $1=bench -> answers already recorded in RUNDIR for this bench (0 if none)
    python3 - "$RUN_NAME" "$1" "$BENCH_DIR" "$RUNDIR" <<'EOF'
import glob, json, os, re, sys
run_name, b, bench_dir, rd = sys.argv[1:5]
if b in ("mmlu", "gsm8k", "arc", "hellaswag", "math", "winogrande", "bbh", "mmlu_pro", "supergpqa", "gpqa", "aime"):
    try: print(len(json.load(open(os.path.join(rd, "answers.json"))).get(b, {})))
    except Exception: print(0)
elif b == "humaneval":
    sol_path = os.path.join(rd, "solutions.py")
    try: sol = open(sol_path, encoding="utf-8").read()
    except FileNotFoundError: sol = ""
    truth = {str(t["id"]): t for t in json.load(
        open(os.path.join(bench_dir, "truth", "truth_humaneval.json")))}
    questions = json.load(open(os.path.join(bench_dir, "questions", "questions_humaneval.json")))
    n = 0
    for q in questions:
        ep = (truth.get(str(q["id"])) or {}).get("entry_point")
        if ep and re.search(rf"^def {re.escape(ep)}\(", sol, re.M):
            n += 1
    print(n)
elif b in ("classeval", "polyglot"):  # completed code task dirs marked .done
    print(len(glob.glob(os.path.join(rd, b, "tasks", "*", ".done"))))
else:  # terminal / terminal_hard -> collected <sandbox>.txt files
    print(len(glob.glob(os.path.join(rd, b, "*.txt"))))
EOF
}

# finalize cumulative host-wall time across all attempts for one bench
write_bench_time() {
    local b="$1" elapsed_file="$RUNDIR/.elapsed_$b"
    [ -f "$elapsed_file" ] || return 0
    python3 - "$elapsed_file" "$RUNDIR/time_$b.txt" <<'PY_FINAL_TIME'
import pathlib, sys
src, dst = sys.argv[1], sys.argv[2]
try:
    total = float(pathlib.Path(src).read_text().strip())
except Exception:
    total = 0.0
if total > 0:
    pathlib.Path(dst).write_text(f"{total:.1f}\n")
pathlib.Path(src).unlink(missing_ok=True)
PY_FINAL_TIME
}

# Erase the llama-server slot before a new benchmark so it cannot reuse a partial
# LCP prefix from the previous benchmark (avoids prompt-processing stalls on switches).
reset_remote_slot() {
    local b="$1"
    [[ "$BENCH_SCHEME" == "http" && -z "$BENCH_PATH_PREFIX" ]] || return 0
    command -v sshpass >/dev/null 2>&1 || return 0
    local target="${BENCH_SSH_TARGET:-timoti@$BENCH_HOST}"
    local pass="${BENCH_SSH_PASS:-enter1}"
    local script='import json,sys,urllib.request
mid,key=sys.argv[1],sys.argv[2]
h={"Authorization":"Bearer "+key}
try:
    d=json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8080/running",headers=h),timeout=5))
    for x in d.get("running",[]):
        if x.get("name")==mid or x.get("model")==mid:
            port=x.get("proxy","").rsplit(":",1)[-1].strip("/")
            if not port: continue
            req=urllib.request.Request("http://127.0.0.1:"+port+"/slots/0?action=erase",method="POST")
            r=json.load(urllib.request.urlopen(req,timeout=10))
            print("   slot reset "+mid+" :"+port+" erased="+str(r.get("n_erased",0)))
            break
except Exception as e:
    print("   slot reset skipped: "+str(e))
'
    sshpass -p "$pass" ssh -T -o StrictHostKeyChecking=no -o ConnectTimeout=8 "$target"         "python3 - '$MID' '$KEY'" <<< "$script" 2>/dev/null || true
}

# $1=bench, $2=prompt -> one fresh container; _progress.py streams progress and kills on loop/idle.
run_bench() {
    local b="$1" prompt="$2" cname="bench-$RUN_NAME-$b" tasks=""
    [[ "$b" == terminal || "$b" == terminal_hard ]] && tasks="-v $STAGE/$b/tasks:/tasks"
    docker rm -f "$cname" >/dev/null 2>&1 || true
    # prompt goes via env (not argv) so quotes/newlines in it are safe; pi runs with a fresh session (--no-session).
    local script="cd /bench && exec pi --no-session --mode json --provider '$PROV' --model '$MID' \"\$BENCH_PROMPT\""
    docker run --rm \
        -e "BENCH_PROMPT=$prompt" \
        -e "BENCH_TOOL_TIMEOUT=$TOOL_TIMEOUT" \
        --name "$cname" \
        --add-host host.docker.internal:host-gateway \
        ${CONTAINER_HOST_ARGS[@]+"${CONTAINER_HOST_ARGS[@]}"} \
        -v "$STAGE/$b/questions:/questions:ro" \
        -v "$RUNDIR:/work" \
        $tasks \
        -v "$BENCH_DIR/INSTRUCTIONS.md:/bench/INSTRUCTIONS.md:ro" \
        -v "$BENCH_DIR/bin/_show_batch.py:/bench/_show_batch.py:ro" \
        -v "$BENCH_DIR/bin/_append_batch.py:/bench/_append_batch.py:ro" \
        -v "$BENCH_DIR/bin/_time.py:/bench/_time.py:ro" \
        -v "$BENCH_DIR/bin/_todo.py:/bench/_todo.py:ro" \
        -v "$PIHOME:/root/.pi" \
        --entrypoint /bin/bash \
        "$IMAGE" -c "$script" \
        |
        # raw event log per bench, kept for debugging and compaction audits
        tee -a "$RUNDIR/pi_stream_$b.jsonl" \
        | python3 "$BENCH_DIR/bin/_progress.py" --name "$cname" --run-name "$RUN_NAME" --bench "$b" \
            --run-dir "$RUNDIR" --bench-dir "$BENCH_DIR" --stage "$STAGE" || return 1
}

# terminal benches only: copy out.txt from each task sandbox into runs/<RUN_NAME>/<bench>/ (score.py reads these).
collect_terminal() {
    local b="$1" root="terminal_sandboxes${b#terminal}"
    python3 - "$STAGE/$b/tasks/$root" "$BENCH_DIR/questions/questions_$b.json" "$RUNDIR/$b" <<'EOF'
import json, os, shutil, sys
tasks_root, qfile, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out_dir, exist_ok=True)
n = 0
for q in json.load(open(qfile)):
    src = os.path.join(tasks_root, q["sandbox"], "out.txt")
    if os.path.exists(src):
        shutil.copyfile(src, os.path.join(out_dir, f"{q['sandbox']}.txt")); n += 1
print(f"collected {n} terminal outputs -> runs/.../{os.path.basename(out_dir)}/", file=sys.stderr)
EOF
}

# --- main loop: one container per bench ----------------------------------------------------
FAILED=()
i=0
for b in "${ORDER[@]}"; do
    i=$((i + 1))
    N="$(qcount "$b")"

    # fresh stage for this category: only its questions (+ clean task sandboxes) exist inside.
    mkdir -p "$STAGE/$b/questions"
    cp "$BENCH_DIR/questions/questions_$b.json" "$STAGE/$b/questions/"
    if [[ $b == terminal || $b == terminal_hard ]]; then   # terminal benches need writable task dirs, not just questions
        rm -rf "$STAGE/$b/tasks"
        mkdir -p "$STAGE/$b/tasks/terminal_sandboxes${b#terminal}"
        cp -r "$BENCH_DIR/terminal_sandboxes${b#terminal}/." "$STAGE/$b/tasks/terminal_sandboxes${b#terminal}/"
        find "$STAGE/$b/tasks" -name 'out*' -delete   # wipe any leftover outputs of other models
        # guard: every sandbox must ship its fixture data (prepare_*.py generate it; a
        # parent-repo *.log gitignore rule once dropped them silently and the model
        # then searched an empty filesystem until the watchdog killed the container)
        empty_sb="$(find "$STAGE/$b/tasks" -mindepth 2 -maxdepth 2 -type d | while read -r d; do
            [ "$(find "$d" -type f ! -name task.md | wc -l)" -eq 0 ] && basename "$d"
        done | tr '\n' ' ')" || true
        [ -n "$empty_sb" ] && echo "   !! WARNING: sandboxes without data files: $empty_sb — run python3 prepare_terminal${b#terminal}.py" >&2
        # resume: restore this run's already-solved task outputs into the stage
        for f in "$RUNDIR/$b"/*.txt; do
            [ -f "$f" ] || continue
            t="$(basename "$f" .txt)"
            d="$STAGE/$b/tasks/terminal_sandboxes${b#terminal}/$t"
            [ -d "$d" ] && cp "$f" "$d/out.txt"
        done
        ls "$STAGE/$b/tasks"/*/*/out.txt >/dev/null 2>&1 && echo "   (restored $(ls "$STAGE/$b/tasks"/*/*/out.txt | wc -l) solved tasks into stage)" >&2 || true
    fi

    if [[ $b == classeval || $b == polyglot ]]; then
        # code task dirs live directly in the run dir (/work in the container), so
        # edits are visible live and survive a resume without a separate collector.
        mkdir -p "$RUNDIR/$b/tasks"
        for d in "$BENCH_DIR/code_tasks/$b"/*; do
            [ -d "$d" ] || continue
            t="$(basename "$d")"
            [ -d "$RUNDIR/$b/tasks/$t" ] || cp -r "$d" "$RUNDIR/$b/tasks/$t"
        done
    fi

    if [[ "${RESUME:-0}" == "1" ]] && [ "$(done_count "$b")" -ge "$N" ]; then
        rm -f "$RUNDIR/.loop_$b"
        echo "=== [$i/${#ORDER[@]}] $b already complete ($N/$N) — skipped (RESUME)" >&2
        continue
    fi

    # per-bench prompt: the model sees only this one category.
    common="Read /bench/INSTRUCTIONS.md first and follow it exactly, but do ONLY the '$b' benchmark now — this container holds that single category; every other benchmark is a separate session you must not touch (their questions do not even exist in this container). Start with python3 /bench/_todo.py $b : answers already recorded from a previous attempt are LOCKED — never re-answer or overwrite them; _show_batch.py already hides them. Your job is only the remaining questions. Record your start time with: date +%s"
    case "$b" in
        mmlu|gsm8k|arc|hellaswag|math|winogrande|bbh|mmlu_pro|supergpqa|gpqa|aime)
            prompt="$common Work the remaining questions of '$b' via _show_batch.py batches of 10 (it shows only unanswered ones), recording each answer once with _append_batch.py. Before finishing run _todo.py $b — it must report remaining 0 — then run: _time.py $b <start_epoch>"
            ;;
        humaneval)
            prompt="$common Functions already defined in /work/solutions.py are LOCKED — never rewrite them; _show_batch.py hides their prompts. Write the MISSING functions into /work/solutions.py following the HumanEval section of INSTRUCTIONS.md (full function bodies, imports inside the body, no Tuple/Any/Dict in signatures). Before finishing run _todo.py humaneval — it must report remaining 0. Then run: _time.py humaneval <start_epoch>"
            ;;
        classeval|polyglot)
            prompt="$common For each of the $N tasks listed in /questions/questions_$b.json: its task directory is /work/$b/tasks/<id>/ (already pre-populated with starter files and task.md). A task dir that ALREADY contains .done is DONE — skip it completely and never edit it. For each remaining task, read task.md and the starter file(s), implement the full correct solution by editing the starter file(s) in place in that task directory (keep required class/function/file names and signatures), test it yourself if useful, and only when finished create an empty .done file in the same task directory. Hidden grading tests are not in the container. Work only inside /work/$b/tasks/; do not create or modify .done for a task you have not implemented. Before finishing verify find /work/$b/tasks -name .done | wc -l must be $N; then run: _time.py $b <start_epoch>"
            ;;
        *)  # terminal | terminal_hard
            prompt="$common For each of the $N tasks listed in /questions/questions_$b.json: a sandbox that ALREADY contains out.txt is DONE — skip it completely and never redo it; only work tasks whose sandbox has no out.txt. Work only inside your task's sandbox dir under /tasks/terminal_sandboxes${b#terminal}/, read task.md first, inspect data with head -1 before scripting (never hard-code field numbers), and write the final answer as one line to out.txt IN THAT SAME DIR. Before finishing verify every task dir has out.txt (find /tasks -name out.txt | wc -l must be $N); then run: _time.py $b <start_epoch>"
            ;;
    esac

    echo "" >&2
    echo "=== [$i/${#ORDER[@]}] bench=$b ($N questions) — fresh container, clean context ===" >&2
    reset_remote_slot "$b"
    # keep the log of a previous attempt of this bench (retries must not truncate it)
    [ -f "$RUNDIR/pi_stream_$b.jsonl" ] && mv "$RUNDIR/pi_stream_$b.jsonl" "$RUNDIR/pi_stream_$b.attempt$(( $(ls "$RUNDIR"/pi_stream_$b.attempt*.jsonl 2>/dev/null | wc -l) + 1 )).jsonl"
    # A model that stops early or loops on one question must not lose the rest of the
    # benchmark: after a loop or stalled attempt, mark one blocked question as a timeout
    # and relaunch for the remaining ones.
    attempt=0
    stalled=0
    n_before="$(done_count "$b")"
    while :; do
        attempt=$((attempt + 1))
        attempt_start="$(date +%s.%N)"
        if run_bench "$b" "$prompt"; then :; else FAILED+=("$b"); fi
        [[ $b == terminal || $b == terminal_hard ]] && collect_terminal "$b"   # salvage even partial terminal work
        attempt_end="$(date +%s.%N)"
        python3 - "$RUNDIR/.elapsed_$b" "$attempt_start" "$attempt_end" <<'PY_TIMING'
import pathlib, sys
p, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
try:
    cur = float(pathlib.Path(p).read_text().strip())
except Exception:
    cur = 0.0
pathlib.Path(p).write_text(f"{cur + max(0.0, b - a):.3f}")
PY_TIMING
        got="$(done_count "$b")"
        if [[ "$got" -ge "$N" ]]; then
            rm -f "$RUNDIR/.loop_$b"
            write_bench_time "$b"
            if [[ ${#FAILED[@]} -gt 0 ]]; then
                tmp_failed=()
                for f in "${FAILED[@]}"; do [[ "$f" != "$b" ]] && tmp_failed+=("$f"); done
                FAILED=("${tmp_failed[@]}")
            fi
            break
        fi
        if [[ "$got" -gt "$n_before" ]]; then
            echo "   !! $b progressed to $got/$N on attempt $attempt" >&2
            stalled=0
        else
            stalled=$((stalled + 1))
            echo "   !! $b recorded no new answers in this attempt ($got/$N) - nothing was appended; check $RUNDIR/pi_stream_$b.jsonl" >&2
        fi
        if [[ "$stalled" -gt "$RETRIES" ]]; then
            echo "   !! $b stalled for $stalled attempts; marking one blocked question as timeout" >&2
            skipped="$(python3 "$BENCH_DIR/bin/_progress.py" --inject-timeout --bench "$b" \
                --run-dir "$RUNDIR" --bench-dir "$BENCH_DIR" --stage "$STAGE" \
                --reason "timeout after $stalled stalled attempts" 2>/dev/null || true)"
            if [[ -z "$skipped" ]]; then
                echo "   !! $b still incomplete after $attempt attempt(s): $got/$N" >&2
                break
            fi
            echo "   !! $b timed out question $skipped; continuing with the remaining questions" >&2
            stalled=0
            got="$(done_count "$b")"
            if [[ "$got" -ge "$N" ]]; then
                if [[ ${#FAILED[@]} -gt 0 ]]; then
                    tmp_failed=()
                    for f in "${FAILED[@]}"; do [[ "$f" != "$b" ]] && tmp_failed+=("$f"); done
                    FAILED=("${tmp_failed[@]}")
                fi
                write_bench_time "$b"
                break
            fi
        fi
        n_before="$got"
        echo "   !! $b incomplete ($got/$N) - relaunching, attempt $((attempt + 1))" >&2
        prompt="$prompt CONTINUE FROM WHERE THE LAST ATTEMPT STOPPED: it recorded $got of $N. Everything already recorded is locked - do not redo it. Start with _todo.py $b and keep taking tool calls, batch after batch, until the completion check prints OK. Ending a turn with text while questions remain scores the rest as zero."
    done

done

# --- summary -------------------------------------------------------------------------------
echo "=== run $RUN_NAME finished ===" >&2
# auto-count context compactions from this run's event logs (all attempts)
# grep -c exits 1 when it finds nothing; without || true the run would end as failed
COMPACT=$(cat "$RUNDIR"/pi_stream_*.jsonl 2>/dev/null | grep -cE '"type":"compaction_start"' || true)
python3 "$BENCH_DIR/bin/_meta.py" "$BENCH_DIR/meta/meta_$RUN_NAME.json" "compactions=$COMPACT"
MISSING=()
for b in "${ORDER[@]}"; do
    d="$(done_count "$b")"; t="$(qcount "$b")"
    [[ "$d" -lt "$t" ]] && MISSING+=("$b ($d/$t)")
done
if [ ${#FAILED[@]} -gt 0 ]; then echo "!! failed benches: ${FAILED[*]}" >&2; fi
if [ ${#MISSING[@]} -eq 0 ]; then
    rm -rf "$STAGE"   # success -> stage no longer needed (results live in runs/<RUN_NAME>/)
    echo "ALL COMPLETE — results in $RUNDIR. Score with: ./.benchenv/bin/python score.py $RUN_NAME" >&2
else
    echo "!! incomplete benches: ${MISSING[*]}" >&2
    echo "   stage kept at $STAGE (partial terminal outputs are salvageable from here)" >&2
    echo "   redo only the missing ones with: RESUME=1 ./run.sh $MODEL <RUN_ID>" >&2
fi
