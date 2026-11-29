#!/usr/bin/env bash
# Steps 2-7 of docs/PIPELINE.md for one episode: transcript, silence map,
# loudness, non-speech noise, screen changes, motion, slide OCR.
#
#   scripts/analyze_episode.sh 02-formats
#
# Everything lands in episodes/<episode>/work/ and every step logs to
# episodes/<episode>/logs/analyze_<step>.txt, so a failed step is readable
# without re-running the ones that worked.  The steps are independent outputs;
# a re-run overwrites only what it writes.
set -uo pipefail
cd "$(dirname "$0")/.."
EP="${1:?usage: analyze_episode.sh <episode>}"
export VIDPROJ_EPISODE="$EP"
PY=.venv/bin/python
V=$(ls episodes/"$EP"/source/*.mp4 | head -1)
ID=$(basename "$V" .mp4)
W=episodes/"$EP"/work
L=episodes/"$EP"/logs
mkdir -p "$W" "$L"
echo "episode=$EP source=$V"

step() {
  name="$1"; shift
  echo "--- $name"
  if "$@" > "$L/analyze_$name.txt" 2>&1; then
    echo "    ok -> logs/analyze_$name.txt"
  else
    echo "    FAILED (see logs/analyze_$name.txt)"; tail -5 "$L/analyze_$name.txt"
    return 1
  fi
}

# 2. word-level transcript from the YouTube auto-CC VTT
step vtt      "$PY" scripts/parse_vtt.py "episodes/$EP/source/$ID.ru.vtt" "$W/speech.json"

# 3. raw silence map.  build_plan.py reads work/silence_raw.txt by name, so this
# step writes that file itself (ffmpeg prints the map on stderr) and the log is
# a copy of it, not the other way round.
echo "--- silence"
ffmpeg -y -i "$V" -vn -af "silencedetect=noise=-35dB:d=0.17" -f null - \
    > "$W/silence_raw.txt" 2>&1
cp "$W/silence_raw.txt" "$L/analyze_silence.txt"
echo "    $(grep -c silence_start "$W/silence_raw.txt") silences -> work/silence_raw.txt"

# 4. loudness + spectral shape -> rms.npy, flat.npy, audio_stats.json
step audio    "$PY" scripts/analyze_audio.py "$V" "$W"

# 5. breaths / hums (invisible to the transcript: auto-CC deletes them)
step hum      "$PY" scripts/detect_hum.py "$V" "$W/hum.json"

# 6. screen changes and motion (motion2fps.npy + thumbs2fps.npy)
step slides   "$PY" scripts/detect_slides.py "$V" "$W/screens.json" --fps 4 --thr 18
step motion   "$PY" scripts/analyze_motion.py "$V" "$W"

# 7. what the screen says, and when
step ocr      "$PY" scripts/extract_slides.py "$V" "$W/slides.json" --thr 4 --min-hold 25

echo "--- done"
ls -la "$W"
