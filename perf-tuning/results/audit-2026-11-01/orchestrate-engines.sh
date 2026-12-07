#!/usr/bin/env bash
# ============================================================================
# AUDIT PHASE 1+2 — runs fully detached (setsid), independent of the agent.
#
# WHY DETACHED: the agent's own model (avalon-qwen3.8-flash-next-C2) is
# resident on GPU1 (Gigabyte) and occupies ~16.1 GB, leaving ~196 MiB free.
# Every previous "engine matrix" number was measured with that model loaded,
# so competing engines either OOM'd or silently spilled to CPU. To measure
# honestly we must unload the agent first, then restore it.
#
# Order: unload agent -> llama-bench matrix on GPU1 (device-pinned) ->
#        restore llama-swap -> HTTP matrix (Strata + Avalon) -> preload agent -> DONE
# ============================================================================
set +e
OUT=/tmp/audit2; mkdir -p "$OUT"
exec > >(tee -a "$OUT/audit.log") 2>&1

M27="/media/timoti/Storage/lmstudio/models/RentedNoodle/Qwen3.8-27B-GSQ-RCO-IQ3_XXS-Uncensored/Qwen3.8-27B-GSQ-RCO-IQ3_XXS-Uncensored-v1.1.gguf"
M4B="/media/timoti/Storage/lmstudio/models/abenzerps/Spark-X2.6-4B-Uncensored-GSQ-RCO-GGUF/Spark-X2.6-4B-GSQ-RCO-IQ4_XS.gguf"
MAV="/media/timoti/Storage/lmstudio/models/freriadoc/Qwen3.8-Flash-Next-Avalon-GGUF/Qwen3.8-Flash-Next-Avalon-IQ3KS-00001-of-00033.gguf"

R101=/opt/rocm/core-10.1/lib
R713=/opt/rocm/core-7.13/lib
R717=/media/timoti/Data/llama-builds/llama-b1347-rocm-gfx120X
VK=/home/timoti/mesa-build/radeon_icd.json

B_RDNA=/home/timoti/Downloads/llama.cpp/build/bin/llama-bench       # rdna-boosts 561696677
B_LATEST=/home/timoti/Downloads/llama-latest/build/bin/llama-bench  # upstream Vulkan 4ff829e
B_ROCM=/home/timoti/Downloads/llama-rocm-gfx120X/llama-bench         # stock ROCm fork 8172e65
B_B1347=/media/timoti/Data/llama-builds/llama-b1347-rocm-gfx120X/llama-bench
B_AVALON=/home/timoti/Avalon/build/bin/llama-bench                  # built from Avalon tree

# Long load = stable averages. r=3 per user's decision (bigger prompts/gens
# instead of more repeats). tg=512 tokens, greedy, no early EOS.
PP="512,2048,8192,16384"
TG=512
R=3

restore() {
  echo "--- RESTORE llama-swap (agent returns) $(date -Is)"
  pkill -KILL -f 'llama-bench' 2>/dev/null; sleep 2
  curl -s --max-time 3 http://127.0.0.1:8080/v1/models >/dev/null 2>&1 && { echo "already up"; return; }
  cd /home/timoti/llama-swap
  setsid nohup ./llama-swap --config config.yml --listen 0.0.0.0:8080 > "$OUT/llama-swap.log" 2>&1 &
  for i in $(seq 1 30); do curl -s --max-time 3 http://127.0.0.1:8080/v1/models >/dev/null 2>&1 && break; sleep 2; done
  # preload the agent's model so the agent can resume immediately
  curl -s --max-time 400 http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' \
    -d '{"model":"avalon-qwen3.8-flash-next-C2","messages":[{"role":"user","content":"hi"}],"max_tokens":1}' > /dev/null 2>&1
  echo "restored."
}
trap restore EXIT

echo "==================== AUDIT START $(date -Is) ===================="
echo "--- STEP 0: unload agent (stop llama-swap + Avalon server on GPU1)"
pkill -TERM -f 'llama-swap --config'; sleep 5
pkill -TERM -f 'Avalon/build/bin/llama-server'; sleep 8
pkill -KILL -f 'Avalon/build/bin/llama-server'; sleep 5
for i in $(seq 1 40); do
  free=$(/home/timoti/Downloads/llama.cpp/build/bin/llama-bench --list-devices 2>/dev/null | awk '/ROCm1/{print $NF}')
  echo "GPU1 free_field=$free"
  case "$free" in *16[0-9][0-9][0-9]*MiB*) echo "GPU1 freed"; break;; esac
  sleep 3
done
rocm-smi --showmeminfo vram 2>/dev/null | grep -E "GPU\[1\].*Used"

# --- HIP engines: HIP_VISIBLE_DEVICES=1 makes ONLY Gigabyte visible -> no split
hb() { # $1=tag $2=bin $3=model $4=libpath  (HIP, pinned to GPU1)
  local tag=$1 bin=$2 model=$3 lib=$4
  echo "=== BENCH $tag $(date -Is)"
  [ -x "$bin" ] || { echo "SKIP{$tag} missing=$bin"; return; }
  LD_LIBRARY_PATH="$lib" HIP_VISIBLE_DEVICES=1 timeout 2400 "$bin" -m "$model" \
    -p "$PP" -n "$TG" -r "$R" -fa on -b 4096 -ub 2048 -ctk f16 -ctv f16 -dev ROCm0 \
    -o csv > "$OUT/b_$tag.csv" 2> "$OUT/b_$tag.err"
  local rc=$?; echo "rc=$rc"
  if [ $rc -ne 0 ]; then echo "FAIL{$tag} rc=$rc"; tail -4 "$OUT/b_$tag.err"; return; fi
  python3 - "$OUT/b_$tag.csv" "$tag" <<'PY'
import csv,sys
f,tag=sys.argv[1],sys.argv[2]
rows=[l for l in open(f) if ',' in l and not l.startswith(('WARNING','ggml'))]
for r in csv.DictReader(rows):
    if 'avg_ts' not in r: continue
    n,g=int(r['n_prompt']),int(r['n_gen'])
    print(f"RES{{{tag}}} {'pp'+str(n) if n else 'tg'+str(g)} {float(r['avg_ts']):.1f} +/-{float(r['stddev_ts']):.1f} dev={r['devices']}")
PY
}

echo "--- STEP 1: llama-bench matrix, Qwen3.8-27B IQ3_XXS, GPU1 pinned, r=$R"
hb "rdna101_27b"    "$B_RDNA"   "$M27" "$R101"
hb "rdna713_27b"    "$B_RDNA"   "$M27" "$R713"
hb "rdna717_27b"    "$B_RDNA"   "$M27" "$R717"
hb "b1347_717_27b"  "$B_B1347"  "$M27" "$R717"
hb "stock101_27b"   "$B_ROCM"   "$M27" "$R101"
echo "=== BENCH vulkan1_27b (Vulkan1 = Gigabyte, pinned) $(date -Is)"
VK_ICD_FILENAMES=$VK timeout 2400 "$B_LATEST" -m "$M27" -p "$PP" -n "$TG" -r "$R" -fa on \
  -b 4096 -ub 2048 -ctk f16 -ctv f16 -dev Vulkan1 -o csv > "$OUT/b_vulkan1_27b.csv" 2> "$OUT/b_vulkan1_27b.err"
echo "rc=$?"; tail -3 "$OUT/b_vulkan1_27b.err"

echo "--- STEP 2: same matrix, Spark 4B"
hb "rdna101_4b"   "$B_RDNA"  "$M4B" "$R101"
hb "rdna717_4b"   "$B_RDNA"  "$M4B" "$R717"
hb "stock101_4b"  "$B_ROCM"  "$M4B" "$R101"
echo "=== BENCH vulkan1_4b $(date -Is)"
VK_ICD_FILENAMES=$VK timeout 1800 "$B_LATEST" -m "$M4B" -p "$PP" -n "$TG" -r "$R" -fa on \
  -b 4096 -ub 2048 -ctk f16 -ctv f16 -dev Vulkan1 -o csv > "$OUT/b_vulkan1_4b.csv" 2> "$OUT/b_vulkan1_4b.err"
echo "rc=$?"

echo "--- STEP 3: Avalon engine measured with ITS OWN llama-bench (no HTTP, no MTP)"
hb "avalon101_flashnext" "$B_AVALON" "$MAV" "$R101"

echo "--- STEP 4: restore llama-swap, then HTTP matrix (fixed harness) ---"
restore; trap - EXIT
cd /home/timoti/ai-driven-projects/perf-bench
python3 bench.py --host 127.0.0.1 --port 8080 --model qwen3.8-flash-IQ3_XXS \
  --tests prefill,tests/long.json --tag audit-strata-xxs-r3 --repeat 3 --timeout 900 > "$OUT/http_strata.log" 2>&1
echo "strata rc=$?"; tail -12 "$OUT/http_strata.log"
python3 bench.py --host 127.0.0.1 --port 8080 --model avalon-qwen3.8-flash-next-C2 \
  --tests prefill,tests/long.json --tag audit-avalon-swap-r3 --repeat 3 --timeout 900 > "$OUT/http_avalon.log" 2>&1
echo "avalon rc=$?"; tail -12 "$OUT/http_avalon.log"

# final: make sure the agent's model is warm again
curl -s --max-time 400 http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"model":"avalon-qwen3.8-flash-next-C2","messages":[{"role":"user","content":"hi"}],"max_tokens":1}' >/dev/null 2>&1
restore
date -Is > "$OUT/DONE"
echo "==================== AUDIT DONE $(date -Is) ===================="
