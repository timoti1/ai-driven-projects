#!/usr/bin/env bash
# ============================================================================
# AUDIT PHASE 3 — Strata measured on GPU1 (Gigabyte) with NO other 125B model
# resident.
#
# WHY: Strata IQ3_XXS and Avalon are BOTH Qwen3.8-Flash-Next 125B MoE and both
# need GPU1 + large CPU expert offload. With Avalon resident, loading Strata
# thrashed RAM and produced 3.7 tps prefill (garbage). Each 125B engine must be
# measured alone. Unloading Avalon unloads the agent, hence detached execution
# with a guaranteed restore at the end.
# ============================================================================
set +e
OUT=/tmp/audit3; mkdir -p "$OUT"
exec > >(tee -a "$OUT/audit.log") 2>&1

PB=/home/timoti/ai-driven-projects/perf-bench
SWAP=/home/timoti/llama-swap/llama-swap
CFG=/home/timoti/llama-swap/config.yml

restore() {
  echo "--- RESTORE: llama-swap + Avalon agent $(date -Is)"
  pkill -KILL -f 'strata' 2>/dev/null; sleep 3
  curl -s --max-time 3 http://127.0.0.1:8080/v1/models >/dev/null 2>&1 || {
    cd /home/timoti/llama-swap
    setsid nohup ./llama-swap --config config.yml --listen 0.0.0.0:8080 > "$OUT/llama-swap.log" 2>&1 &
  }
  for i in $(seq 1 40); do curl -s --max-time 3 http://127.0.0.1:8080/v1/models >/dev/null 2>&1 && break; sleep 2; done
  curl -s --max-time 600 http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' \
    -d '{"model":"avalon-qwen3.8-flash-next-C2","messages":[{"role":"user","content":"hi"}],"max_tokens":1}' >/dev/null 2>&1
  echo "restored $(date -Is)"
}
trap restore EXIT

echo "==================== AUDIT3 START $(date -Is) ===================="
echo "buffer 240s so the agent can document results before its model is released"
sleep 240
# wait for phase 1+2 to finish (it preloads Avalon, which must be released)
for i in $(seq 1 240); do [ -f /tmp/audit2/DONE ] && break; sleep 10; done
echo "phase1+2 done marker: $(cat /tmp/audit2/DONE 2>/dev/null || echo none)"

echo "--- unload everything (Avalon agent included) $(date -Is)"
pkill -TERM -f 'llama-swap --config'; sleep 5
pkill -TERM -f 'Avalon/build/bin/llama-server'; sleep 10
pkill -KILL -f 'Avalon/build/bin/llama-server'; pkill -KILL -f 'llama-swap --config'; sleep 5
free -g | head -2
/home/timoti/Downloads/llama.cpp/build/bin/llama-bench --list-devices 2>&1 | grep -E "ROCm[01]"

echo "--- start llama-swap fresh (lazy: nothing loaded yet) $(date -Is)"
cd /home/timoti/llama-swap
setsid nohup ./llama-swap --config config.yml --listen 0.0.0.0:8080 > "$OUT/llama-swap.log" 2>&1 &
for i in $(seq 1 40); do curl -s --max-time 3 http://127.0.0.1:8080/v1/models >/dev/null 2>&1 && break; sleep 2; done
curl -s --max-time 5 http://127.0.0.1:8080/v1/models | head -c 120; echo

echo "--- warm load Strata IQ3_XXS alone (this takes minutes) $(date -Is)"
curl -s --max-time 900 http://127.0.0.1:8080/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"model":"qwen3.8-flash-IQ3_XXS","messages":[{"role":"user","content":"hi"}],"max_tokens":4}' | head -c 300
echo; date -Is
free -g | head -2
/home/timoti/Downloads/llama.cpp/build/bin/llama-bench --list-devices 2>&1 | grep -E "ROCm[01]"

echo "--- BENCH Strata (fixed harness: greedy, min_tokens, r=3, long gens) $(date -Is)"
cd $PB
python3 bench.py --host 127.0.0.1 --port 8080 --model qwen3.8-flash-IQ3_XXS \
  --tests prefill,tests/long.json --tag audit-strata-alone-r3 --repeat 3 --timeout 900 > "$OUT/http_strata.log" 2>&1
echo "rc=$?"; tail -16 "$OUT/http_strata.log"

echo "--- Strata NATIVE benchmark (--bench-pp / --bench-tg), 3 invocations $(date -Is)"
S=/media/timoti/Data/repos/Strata/work-rx9070/b/strata
R717=/media/timoti/Data/llama-builds/llama-b1347-rocm-gfx120X
for i in 1 2 3; do
  LD_LIBRARY_PATH=$R717 \
  STRATA_HIPBLASLT_TUNING=/media/timoti/Data/repos/Strata/tools/hip/gfx1201-hipblaslt-100202.txt \
  STRATA_HIP_WMMA=1 HIP_VISIBLE_DEVICES=1 \
  timeout 1500 "$S" --pack /media/timoti/Data/Strata-data/packs/sc117_iq3xxs \
    --native /media/timoti/Storage/lmstudio/models/SC117-abl/IQ3_XXS/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-IQ3_XXS-00001-of-00002.gguf \
    --ple-gguf /media/timoti/Storage/lmstudio/models/SC117-abl/IQ3_XXS/Qwen3.8-Flash-Next-GSQ-RCO-abliterated-IQ3_XXS-00002-of-00002.gguf \
    --expert-profile /media/timoti/Data/repos/Strata/data/expert-profile.bin --expert-cache auto \
    --prefill auto --spec 4 --spec-min-p 0.5 --mtp /media/timoti/Storage/lmstudio/models/SC117-abl/strata/rt \
    --max-context 32768 --kv int8 --kv-resident 20480 --vram-reserve-mib 704 --mtp-hnorm stream \
    --gpu 1 --bench-pp 8192 --bench-tg 512 > "$OUT/native_$i.log" 2>&1
  echo "native run $i rc=$?"; grep -iE "pp|tg|tok/s|tps" "$OUT/native_$i.log" | tail -6
done

restore
date -Is > "$OUT/DONE"
echo "==================== AUDIT3 DONE $(date -Is) ===================="
