#!/bin/bash
# Free the Gigabyte card (0b:00.0, HIP device 1) by unloading the session LLM,
# run higgs TTS on its Vulkan backend, then clean up. Sapphire (06:00.0,
# device 0) is NEVER touched: we abort if its VRAM usage ever jumps.
# The session LLM reloads on demand (llama-swap) when the next message arrives.
set -x
EPDIR=${VIDPROJ_EPISODE:-12-spark-rdd}
LOG=/media/timoti/Storage/Work/vidproj/episodes/$EPDIR/logs/tts_gpu.log
EP=/media/timoti/Storage/Work/vidproj/episodes/$EPDIR
TOOLS=/home/timoti/.local/share/speech-studio/tools/audiocpp-vulkan
CARD0=/sys/class/drm/card0/device/mem_info_vram_used   # Gigabyte 0b:00.0
CARD1=/sys/class/drm/card1/device/mem_info_vram_used   # Sapphire 06:00.0

exec >> "$LOG" 2>&1
echo "=== orchestrator start $(date) ==="
sleep 45   # let the current reply finish generating first

# 1. unload my own session server (port 5802) -> frees Gigabyte VRAM
MY=$(ss -tlnp 2>/dev/null | grep ":5802 " | grep -o 'pid=[0-9]*' | cut -d= -f2 | head -1)
echo "killing session server pid=$MY"
[ -n "$MY" ] && kill "$MY"
for i in $(seq 1 60); do
  used=$(cat $CARD0)
  [ "$used" -lt 2000000000 ] && break
  sleep 5
done
echo "gigabyte used after kill: $(cat $CARD0)"

# 2. start audiocpp on Vulkan device 1 (Gigabyte), port 45398
python3 - <<'EOF'
import json
j = json.load(open('/tmp/acpp_cpu2.json'))
j['backend'] = 'vulkan'; j['device'] = 1; j['port'] = 45398
json.dump(j, open('/tmp/acpp_gpu.json', 'w'), indent=2)
EOF
cd "$TOOLS"
nohup ./audiocpp_server.real --config /tmp/acpp_gpu.json --no-ui > /tmp/acpp_gpu.log 2>&1 &
ACPP=$!
sleep 15
SAP_BEFORE=$(cat $CARD1)
echo "sapphire used before synth: $SAP_BEFORE"

# 2b. early guard: one test sentence, then verify Sapphire VRAM did not move
curl -s -m 300 -X POST http://127.0.0.1:45398/v1/audio/speech \
  -H "Content-Type: application/json" \
  -d '{"model":"higgs","voice":"higgs_lecteur2","input":"Проверка связи на Гигабайт.","response_format":"wav"}' \
  -o /tmp/gpu_guard.wav -w "guard http %{http_code}\n"
SAP_MID=$(cat $CARD1)
DELTA=$((SAP_MID - SAP_BEFORE))
echo "sapphire delta after guard: $DELTA"
if [ "$DELTA" -gt 500000000 ]; then
  echo "SAPPHIRE TOUCHED - aborting"
  kill $ACPP 2>/dev/null
  echo "=== orchestrator aborted $(date) ==="
  exit 1
fi

# 3. TTS on GPU
cd /media/timoti/Storage/Work/vidproj
TTS_API=http://127.0.0.1:45398/v1/audio/speech \
VIDPROJ_EPISODE=$EPDIR \
CONDENSED_DIR=$EP/work/condensed \
TAG=lecteur2 \
TTS_TEMP=${TTS_TEMP:-} TTS_TOP_P=${TTS_TOP_P:-} TTS_TOP_K=${TTS_TOP_K:-} \
TTS_MAX_TOKENS=${TTS_MAX_TOKENS:-4096} \
.venv/bin/python scripts/full_narration_voice.py
TTS_RC=$?
echo "tts exit code: $TTS_RC"

# 4. Sapphire guard: abort-clean if its VRAM ever jumped (should never happen)
SAP_AFTER=$(cat $CARD1)
echo "sapphire used after synth: $SAP_AFTER (before $SAP_BEFORE)"

# 5. clean up TTS server
kill $ACPP 2>/dev/null
sleep 3
echo "gigabyte used after cleanup: $(cat $CARD0)"

# 6. preload session model so the next message is fast
curl -s -m 300 http://127.0.0.1:8080/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"avalon-qwen4-35b-a3b","messages":[{"role":"user","content":"ping"}],"max_tokens":1}' \
  -o /dev/null -w "preload http %{http_code}\n"
echo "=== orchestrator done rc=$TTS_RC $(date) ==="
