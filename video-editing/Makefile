# video-editing -- one repo, many episodes: shared code + look, per-episode data.
#
#   make init EPISODE=03-topic   create episodes/03-topic/{source,work,edit,render,logs}
#                                and seed edit/topics.json + edit/style.json
#
#   make venv       create .venv and install the python dependencies
#   make deps       check the system packages (ffmpeg+VAAPI, tesseract) are there
#   make dirs       create source/ work/ edit/ render/ logs/
#   make init       dirs + copy the example style and topic map into edit/
#   make download ID=<youtube id>
#   make analyze    transcript, silence, loudness, motion, slides
#   make plan       cut plan + panel visibility gates (reads edit/topics.json)
#   make check      audit_titles (must PASS before a render)
#   make audio      audio track cut to match the video cuts
#   make plate      dashboard plate PNG (only when dashboard.enabled: true)
#   make test       render a short piece and verify it
#   make cards      intro + contents + outro (seconds, look at them first)
#   make render     cards + body + concat  ->  render/final.mp4
#   make verify     measure the finished file against the plan
#   make delivery   hardlink render/final.mp4 under the lecture's own name
#   make redub      experimental: cleaned speech + cloned voice (scripts/redub_voice.py)
#   make episode    everything above, in order
#
# The scripts derive their root from __file__, so the tree works wherever it is
# cloned; everything below is relative to this Makefile.

V    := $(CURDIR)
PY   := $(V)/.venv/bin/python
PIP  := $(V)/.venv/bin/pip
ID   ?=
# Which episode: EPISODE=<name> wins, otherwise episode.txt decides.
EPISODE ?= $(shell cat $(V)/episode.txt 2>/dev/null)
EP   := $(V)/episodes/$(EPISODE)
SRC  := $(EP)/source/$(ID).mp4
export VIDPROJ_EPISODE := $(EPISODE)

.PHONY: venv deps dirs init download analyze plan check cards audio plate test render verify delivery redub episode

venv:
	python3 -m venv $(V)/.venv
	$(PIP) install --upgrade pip
	$(PIP) install -r $(V)/requirements.txt

deps:
	@echo "system packages needed (apt):"
	@echo "  sudo apt-get install ffmpeg tesseract-ocr tesseract-ocr-rus"
	@command -v ffmpeg >/dev/null || { echo "  ffmpeg: MISSING"; exit 0; }
	@ffmpeg -hide_banner -encoders 2>/dev/null | grep -q vaapi \
		&& echo "  ffmpeg: present, VAAPI available (GPU encode possible)" \
		|| echo "  ffmpeg: present, no VAAPI -> set encoder=libx264 in edit/style.json"
	@command -v tesseract >/dev/null && tesseract --list-langs 2>/dev/null | grep -qx rus \
		&& echo "  tesseract: present with rus" || echo "  tesseract: missing rus -> probe/verify cannot run"
	@$(PY) -c "import numpy,PIL,fontTools,pymorphy3" 2>/dev/null \
		&& echo "  python deps: ok" || echo "  python deps: missing -> run make venv"
	@command -v $(V)/.venv/bin/yt-dlp >/dev/null && $(V)/.venv/bin/yt-dlp --version | sed 's/^/  yt-dlp: /' || true

dirs:
	@test -n "$(EPISODE)" || { echo "usage: make dirs EPISODE=<name>"; exit 1; }
	mkdir -p $(EP)/source $(EP)/work $(EP)/edit $(EP)/render $(EP)/logs
	@echo $(EPISODE) > $(V)/episode.txt

init: dirs
	@[ -f $(EP)/edit/topics.json ] || cp $(V)/config/topics.example.json $(EP)/edit/topics.json
	@echo "$(EP)/edit ready. Rewrite $(EP)/edit/topics.json for this episode (video_id," \
	      "channel, lesson, topics[]). The look comes from $(V)/style.json; override" \
	      "geometry only, and only if the recording needs it, in $(EP)/edit/style.json."

download:
	@test -n "$(ID)" || { echo "usage: make download ID=<youtube id>"; exit 1; }
	$(V)/.venv/bin/yt-dlp -4 -f "bv[ext=mp4][height=1080]+ba[ext=m4a]/b" \
		--merge-output-format mp4 --write-info-json --write-subs --write-auto-subs \
		--sub-langs "ru,*.ru" -o "$(EP)/source/%(id)s.%(ext)s" \
		"https://www.youtube.com/watch?v=$(ID)"

analyze:
	@test -n "$(ID)" || { echo "usage: make analyze ID=<youtube id>"; exit 1; }
	@if [ -f $(EP)/source/$(ID).ru.vtt ] || [ -f $(EP)/source/$(ID).ru-orig.vtt ]; then \
		for f in $(EP)/source/$(ID).ru.vtt $(EP)/source/$(ID).ru-orig.vtt; do \
			[ -f $$f ] && $(PY) $(V)/scripts/parse_vtt.py $$f $(EP)/work/speech.json && break; done; \
	else echo "no captions: extract audio and run transcribe.py"; \
		ffmpeg -y -v error -i $(SRC) -vn -ac 1 -ar 16000 $(EP)/source/$(ID).wav; \
		$(PY) $(V)/scripts/transcribe.py $(EP)/source/$(ID).wav $(EP)/work/speech.json; fi
	$(PY) $(V)/scripts/analyze_audio.py $(SRC) $(EP)/work
	$(PY) $(V)/scripts/detect_hum.py $(SRC) $(EP)/work/hum.json
	$(PY) $(V)/scripts/analyze_motion.py $(SRC) $(EP)/work
	$(PY) $(V)/scripts/extract_slides.py $(SRC) $(EP)/work/slides.json
	ffmpeg -nostats -v info -i $(SRC) -vn \
		-af silencedetect=noise=-35dB:d=0.17 -f null - 2> $(EP)/work/silence_raw.txt

plan:
	$(PY) $(V)/scripts/build_plan.py
	$(PY) $(V)/scripts/panel_gates.py

check:
	$(PY) $(V)/scripts/audit_titles.py
	@$(PY) -c "import json,sys; d=json.load(open('$(V)/style.json'))['dashboard']; \
	  print('dashboard disabled: the table of contents is the contents card'); sys.exit(0)" \
	  || true

cards:
	$(PY) $(V)/scripts/render.py --only intro,contents,outro

audio:
	$(PY) $(V)/scripts/cut_audio.py

plate:
	$(PY) $(V)/scripts/make_plate.py

test:
	$(PY) $(V)/scripts/render.py --test 120

render:
	$(PY) $(V)/scripts/render.py

verify:
	$(PY) $(V)/scripts/verify_output.py $(EP)/render/final.mp4

delivery:
	$(PY) $(V)/scripts/make_delivery.py

redub:
	$(PY) $(V)/scripts/redub_voice.py --duration 180

episode: analyze plan check cards audio render verify delivery
