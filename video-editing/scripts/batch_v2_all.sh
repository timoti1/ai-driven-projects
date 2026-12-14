#!/bin/bash
# Пакетная пересборка всех серий в стиле v2: higgs anchor+seed, паузы 0.85/1.0,
# TEMPO 1.25, выравнивание громкости/яркости, loudnorm, v2-рендер.
cd /media/timoti/Storage/Work/vidproj
LOG=/tmp/batch_v2.log
: > $LOG
for epdir in episodes/01-etl episodes/02-formats episodes/03-metadata episodes/04-docs \
             episodes/05-architecture episodes/06-load episodes/07-streaming episodes/08-vm \
             episodes/09-mongodb episodes/10-mongodb episodes/11-sql-mongo episodes/12-spark-rdd; do
  ep=$(basename $epdir)
  C=$PWD/$epdir/work/condensed
  echo "=== $ep start $(date +%H:%M:%S) ===" >> $LOG
  # сервер жив?
  if ! curl -s -m 5 http://127.0.0.1:45399/health >/dev/null; then
    pkill -9 -f audiocpp_server 2>/dev/null; sleep 2
    nohup ~/.local/share/speech-studio/tools/audiocpp-vulkan/audiocpp_server.real --config /tmp/acpp_sapphire.json --no-ui > /tmp/acpp_batch.log 2>&1 &
    sleep 14
  fi
  KEY_VER=4 TTS_API=http://127.0.0.1:45399/v1/audio/speech VIDPROJ_EPISODE=$epdir \
    CONDENSED_DIR=$C TAG=anchor VOICE=higgs_anchor_female F0_TRIES=12 \
    .venv/bin/python scripts/full_narration_voice.py >> $LOG 2>&1
  echo "--- $ep synth rc=$? $(date +%H:%M:%S)" >> $LOG
  KEY_VER=4 CONDENSED_DIR=$C TAG=anchor .venv/bin/python scripts/tts_pron_audit.py >> $LOG 2>&1
  R=$PWD/$epdir/render_condensed_v2
  mkdir -p $R
  VIDPROJ_EPISODE=$epdir CONDENSED_DIR=$C \
    NARRATION_META=$C/tts/full_anchor/narration_meta.json RENDER_DIR=$R \
    .venv/bin/python scripts/condensed_render_v2.py >> $LOG 2>&1
  echo "--- $ep render rc=$? $(date +%H:%M:%S)" >> $LOG
done
echo "=== BATCH DONE $(date +%H:%M:%S) ===" >> $LOG
