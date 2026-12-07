#!/usr/bin/env bash
# Reproduction for section 17 (PCIe slot test), Sapphire = GPU 0 = PCIe 3.0 x2.
#
# Batch A (resident models, section 17.1) completed and its CSVs are in this folder.
# Batch B (125B MoE, section 17.2) completed for Strata only; the Avalon load hung the
# machine. The memory guard below is what was missing.
#
# NOTE: this original script lived in /tmp and was lost in the freeze; it is
# reconstructed from the archived logs and the harness invocations.
set +e
OUT=${OUT:-/tmp/slot}; mkdir -p "$OUT"
PB=$HOME/ai-driven-projects/perf-bench
PORT=${PORT:-8081}

# ---- batch A: resident 4B / 27B, llama-bench directly, no proxy -------------------
# HIP: -dev ROCm0 with HIP_VISIBLE_DEVICES=0.  Vulkan: -dev Vulkan0 (RADV_DEVICE does
# NOT restrict devices, so it must be the -dev flag).
for eng in rdna101 rdna717 stock101 vulkan0; do
  for model in 4b 27b; do
    llama-bench -m "$MODEL_FILE[$model]" -ngl 99 -fa 1 -dev "$DEV[$eng]" \
      -p 512,2048,8192,16384 -n 512 -r 3 -b 4096 -ub 2048 -mmp 0 \
      -o csv > "$OUT/a_${eng}_${model}_x2.csv" 2>&1
  done
done

# ---- batch B: 125B MoE through llama-swap ----------------------------------------
# Both engines want the whole 62 GB of system RAM for their expert tables, so only one
# may be loaded at a time, and the page cache must be dropped between them.
config_for_sapphire() {         # copy config.yml, flip every HIP_VISIBLE_DEVICES=1 to 0
  python3 - "$1" "$2" <<'EOF'
import yaml, sys
c = yaml.safe_load(open(sys.argv[1]))
for name, e in c.get('models', {}).items():
    e['env'] = ['HIP_VISIBLE_DEVICES=0' if kv.startswith('HIP_VISIBLE_DEVICES=') else kv
                for kv in (e.get('env') or [])]
yaml.safe_dump(c, open(sys.argv[2], 'w'), sort_keys=False)
EOF
}

# Strata takes its card from "gpu" in its own JSON, not from the swap env, so it needs a
# separate config file with "gpu": 0.
strata_config_for_sapphire() {
  python3 - "$1" "$2" <<'EOF'
import json, sys
c = json.load(open(sys.argv[1])); c['gpu'] = 0; c.pop('port', None)
json.dump(c, open(sys.argv[2], 'w'), indent=2)
EOF
}

drop_caches() { sync; echo 3 | sudo tee /proc/sys/vm/drop_caches >/dev/null; }

require_ram() {                 # $1 = GB needed; refuse to load rather than freeze
  local avail
  avail=$(awk '/available/ {print $7}' <(free -g))
  if [ "${avail:-0}" -lt "$1" ]; then
    echo "ABORT: only ${avail} GB available, need $1 GB — refusing to load (a 125B load"
    echo "       that swaps hard-freezes this box).  Drop caches and retry."
    return 1
  fi
}

load_and_bench() {              # $1 = model id, $2 = tag, $3 = GB of RAM required
  require_ram "${3:-50}" || return 1
  curl -s --max-time 1200 "http://127.0.0.1:$PORT/v1/chat/completions" \
    -H 'Content-Type: application/json' \
    -d "{\"model\":\"$1\",\"messages\":[{\"role\":\"user\",\"content\":\"hi\"}],\"max_tokens\":4}" >/dev/null
  ( cd "$PB" && python3 bench.py --host 127.0.0.1 --port "$PORT" --model "$1" \
      --tests prefill,tests/long.json --tag "$2" --repeat 3 --timeout 1200 ) > "$OUT/$2.log" 2>&1
  curl -s --max-time 60 -X POST "http://127.0.0.1:$PORT/api/models/unload/$1" >/dev/null
  sleep 20
}

# Order matters: measure the engine that is NOT already resident first, so the two 125B
# loads never overlap.  Between them: unload, kill leftovers, drop caches, check RAM.
