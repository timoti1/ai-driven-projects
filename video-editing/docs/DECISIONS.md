# Decisions

Why the pipeline is shaped like this.  Each entry is the reason, what the
alternative was, and what breaks if you "simplify" it.

---

## 1. Cuts are derived from measurement, not from a shot list

**Decision.**  Silence intervals, measured speech spans, per-frame loudness,
screen-motion and slide OCR all get intersected before a single cut is
proposed; the editor chooses a topic map, the script chooses the scalpels.

**Why.**  A 1 h 49 min screen-recorded lecture contains ~758 s of measured
pause across 932 silences.  Cutting those by ear means watching 10 000 seconds.
Cutting them blindly means cutting words.  With a measured speech floor
(−37.6 dB) and a measured silence median (−57.1 dB) there is a 20 dB margin in
which a cut is provably inside dead air, and the script can be trusted to find
every one.

**Alternative rejected.**  One `silencedetect` pass fed straight into
`select`: it cuts through word tails and through drawing pauses, and the
result sounds chopped.

**Breaks if you change it.**  Drop `--edge-max-db` or `--motion-max` and the
next episode clips word endings and jumps over pen strokes.  Those two rules
are what "аккуратненько" means in code.

---

## 2. Frame-grid snapping of every kept boundary

**Decision.**  All kept intervals are snapped to the source frame grid
(`--fps`, default 25) in `build_plan.py`.

**Why.**  A boundary at 412.34 s on a 25 fps stream means frame 412.32 or
412.36, i.e. ffmpeg duplicates or drops a frame at each of 414 boundaries, and
the output duration stops being a sum of frame durations.  After snapping,
`edited_duration` is *exactly* `frames / fps` (6238.56 s) and audio slicing,
the dashboard timeline and `verify_output.py` all agree without tolerances.

**Breaks if you change it.**  A non-snapped plan drifts a few ms per cut, and
the dashboard's topic timings drift with it, so the green tick appears ~0.2 s
late by the end of a 1 h 44 min episode.

---

## 3. One `select` filter instead of 414 `trim`+`concat` pairs

**Decision.**  The body is `[0:v]select='between(t,a,b)+between(t,...)+...'`.

**Why.**  The obvious expression — `split=414` then 414 `trim`s into `concat` —
made ffmpeg hold hundreds of decoded frames and a filter graph whose memory grew
until the process died.  This machine routinely runs ~54 GB of llama.cpp models
in the same box.  `select` keeps RSS flat at ~345 MB and takes the same wall-clock
time, because decoding is the cost either way.

**Alternative rejected.**  `trim`/`concat` (memory blow-up), and cutting into
segments on disk then muxing (`concat demuxer` with 414 files: 414 seek points,
keyframe-aligned so it loses the fine cuts — 0.12 s cuts become 2 s cuts).

**Breaks if you change it.**  `select` alone does *not* renumber timestamps:
see #4.  And a 414-term expression is 143 KB of filtergraph text — fine as a
`-filter_complex_script` file, painful on a command line.

---

## 4. `setpts=N/FRAME_RATE/TB`, not `setpts=PTS-STARTPTS`

**Decision.**  After `select`, timestamps are renumbered frame-by-frame.

**Why.**  `select` throws frames but keeps their original PTS.  Subtracting the
first PTS leaves *gaps* where frames were removed; the following `fps=25` then
fills each gap with a duplicated frame — the output comes out at (almost) the
original length with 414 freeze-frames in it.  That looked like "the cut did
nothing" until durations were compared.  `N/FRAME_RATE/TB` produces a dense,
gapless 25 fps stream, and it is also what makes the audio cut (#5) line up.

**Breaks if you change it.**  Any expression that shifts rather than renumbers
(`PTS-STARTPTS`, `setpts=pts`) silently un-does the edit and stretches the
dashboard overlay relative to the picture.

---

## 5. Audio is cut outside ffmpeg

**Decision.**  `cut_audio.py` writes `render/audio_cut.wav` by slicing a
sample-accurate WAV at the frame-snapped boundaries; `render.py` muxes that WAV.

**Why.**  `aselect` operates on 1024-sample blocks (21.3 ms at 48 kHz), so each
of 414 boundaries keeps or drops a partial block: up to 40 ms per boundary, ~16 s
over the episode, plus a click at every splice because the waveform is cut
mid-cycle.  Sample-exact slicing has neither problem, and it lets `verify_output.py`
compare audio against the plan by cross-correlation (1.0000 at first and last
interval) instead of by ear.

**Alternative rejected.**  `atrim`+`concat` for audio (same block quantisation,
plus 414 concat nodes), and `async=1` resampling (hides the error, does not fix
it, and smears transients).

**Breaks if you change it.**  Muxing the source audio with `aselect` re-introduces
the drift; the dashboard (built from edited seconds) then disagrees with what you
hear — topic N marked done while the lecturer is still on it.

---

## 6. The dashboard lives in the right margin, on a plate, and hides when occupied

**Decision.**  A 320 px column at x=1600, on a rounded translucent plate, drawn
only where `panel_gates.json` allows it.

**Why.**  The source is a MS Paint recording: Paint's canvas stops short of the
screen edge, so below the ribbon and above the taskbar the strip `x ≥ 1600` is
empty grey for most of the runtime.  A bottom strip would cover the drawing area
(a bottom mosaic covered ~12 % of the picture for no gain — that was the first
attempt).  A plate is used rather than free-floating text because the strip is
not empty the whole time: the lecturer opens a browser tab there from 13:49 to
20:30 (source).  `panel_gates.py` measures ink inside the footprint and hides
the whole dashboard — plate, border, clock, labels, ticks, bars — for those
340 s.  A translucent plate that lets a webpage show through looks like a bug;
the plate either belongs there or it is gone.

**Breaks if you change it.**  Move the plate left of x=1600 and it covers the
lecturer's canvas.  Make the gates stricter (lower `visible_ink_share`) and it
hides during harmless mouse movement; looser, and it overlaps content.  Hide the
plate but not the text (or vice versa) and the panel looks broken for a minute.

---

## 7. Plate = premultiplied RGBA PNG overlaid with `eof_action=repeat`, `format=auto`

**Decision.**  `make_plate.py` draws the plate with PIL and bakes alpha
premultiplication into the PNG; `render.py` overlays it as input 2.

**Why.**  ffmpeg has no rounded rectangle: `drawbox` cannot do radius.  A PNG is
the only way to get corners.  And `overlay` blends `out = in*(1-a) + over*a`
(straight alpha), so a normal PNG authored at 72 % alpha over a dark fill lands
about 26 % darker than intended and the accent border bleeds into the corner
anti-aliasing.  Premultiplying in the PNG is what makes measured alpha come out
at 0.674 for an authored 0.66.  `format=auto` is required because `overlay`'s own
`format` option has its own enum and rejects `yuva420p` with an error message
about pixel formats that sends you debugging the wrong thing.

**Alternative rejected.**  `geq`/`drawbox` combos (no rounded corners, CPU
per-pixel), and `boxblur`+`colorchannelmixer` tricks (translucency without a
shape).

**Breaks if you change it.**  Hand-drawing the PNG (GIMP, Inkscape export)
re-introduces straight alpha and the plate darkens.  Regenerate instead.

---

## 8. No pills: the plate itself is the text's background

**Decision.**  Topic rows are plain text.  `text_box` is `false`; legibility
comes from the plate colour (`plate_bg 0x14191f`, a neutral grey) plus a 2 px
black@0.60 outline on every glyph.  Rows also lost their highlight band: a dot
marks the row you are on, a ✓ marks a row you finished, an upcoming row gets
nothing but its own progress bar.

**Why.**  Pills made every row look like a button, so the panel read as a menu
of things to click rather than a table of contents to read; the same objection
applied to the green highlight band, which made three rows look active at once.
The honest question was whether the plate alone can carry the text, and the
answer is measurable: 5.05:1 on a flat canvas and 4.89:1 over a busy moving
pattern, with 22/22 labels read back by tesseract — all while the plate got
*more* transparent (0.72 → 0.66), not less.

What makes that work is `plate_bg`, not `plate_alpha`.  The first attempt at
this design kept the old near-black navy plate (0x0b0f16) at alpha 0.62 and
measured **3.59:1** — a fail.  Lightening the plate to a neutral grey is what
bought the transparency back.  A 1 px outline instead of 2 px at the same
settings also measured 3.59:1: the outline is doing real work, it is not
decoration.

**Breaks if you change it.**  Lower `plate_alpha` or darken `plate_bg` without
re-measuring and the labels fall under 4:1 — on a grey Paint canvas they may
still look fine to you while tesseract stops reading them, which is the same
thing happening to a viewer on a dim laptop.  `probe_dashboard.py` measures it in
half a minute; run it after any change to `palette` or `text_border_*`.  If a
future episode is recorded over a bright slide deck rather than a grey canvas,
set `text_box` back to `true` rather than making the plate opaque.

---

## 9. The panel is a table of contents in the field's vocabulary, anchored to speech

**Decision.**  A row is named for the **concept being demonstrated**, not for the
incidental example that demonstrated it, and not by quoting the speaker.  The
panel of this episode reads as a data-engineering table of contents:
структурированные → полуструктурированные → неструктурированные данные, форматы,
Data Lake, then the pipeline stages (извлечение, фильтрация, очистка,
токенизация, скраппинг, агрегация), этапы, «структуры больше, данных меньше»,
хранение, инструменты, выводы.

Three rules, all enforced or checkable:

- **Example ≠ topic.**  "Перегородки и доллары" is an illustration of what an ETL
  process does, so the row is «Аналогии, объясняющие ETL».  Pictures and audio are
  examples of unstructured data, so the row names the category, not «картинки,
  аудио».  A diagram is drawn at 3860 s, so that row is «Диаграмма: этапы и объём
  работ», not «объём работы».
- **Industry terms stay in English and are never translated or transliterated:**
  `Data Lake`, `ETL`, `Spark`, `Power BI` — not «Дейта Лейк», not «озеро данных».  An abbreviation is spelled out where there is room for it: the row reads
  «ETL: Extract, Transform, Load», not «ETL: E · T · L» — three bare letters
  teach nothing, and the expansion is still the term, not a translation.
  (The earlier fix in the other direction — «Пруд vs океан» → «Лейк и оушен» — was
  still wrong: the field says Data Lake.)
- **Every row carries an `anchor`** — a word the lecturer really says inside its
  window.  `scripts/audit_titles.py` lemmatises the window with pymorphy3 and
  fails the run when the anchor is absent.  With an anchor, words in the title
  that are not spoken («Аналогии», «Диаграмма», «Выводы», «Инструменты») are
  reported as notes: they are the editor's domain vocabulary, which is what makes
  the panel an оглавление rather than a transcript.  Without an anchor the old
  strict rule still applies, so a general name cannot be a guess.

**Why.**  The first pass invented titles ("БД vs ТВ", "Кривая усилий: от хаоса к
порядку", "Слой ETL") — a summarised title is a promise the minute does not keep.
Its mirror-image failure is titling by the example: "Перегородки валюты" is
literally what he says, and tells a viewer nothing about a data-engineering
lecture.  Anchors are what let us fix the second failure without reopening the
first: the name is general, the anchor proves the row points at real content, and
the whole map is still machine-checkable (22/22 anchors found in their windows).

**Breaks if you change it.**  Invented titles make the outro recap lie.  Example
-titled rows make the panel useless as a course outline: nobody searching for
"Data Lake" or "агрегация" finds them, and the recap at the end stops being a
summary of the subject.

---

## 17. Rows you have not reached are dim; rows you have passed are bright

**Decision.**  A panel row is drawn in one of three colours by its state, not one
colour with a marker: upcoming `0x8a95a2` (deliberately recessive), finished
`0xe8eef5` + a `✓`, the live row white + bold + a dot marker.  Measured glyph/plate
contrast: upcoming ~1.5:1, finished ~2.3:1, live ~2.5:1.

**Why.**  The panel has 22 rows and the viewer reads one of them.  Drawing the
other 21 at full brightness makes the column look like a wall of equal text, and
the row that matters does not stand out.  Dimming what has not happened yet turns
the panel into a progress indicator you can read peripherally: the bright block
above the live row *is* "how far we've got", and it grows as the lecture runs.

**How it is verified.**  `probe_dashboard.py` no longer holds every row to the
≥4:1 rule (that would fail the design on purpose).  It classifies rows by state
at the probe time, requires ≥4:1 local contrast and OCR for the rows a viewer
reads, and for upcoming rows requires ink, a visibility floor
(`palette.min_upcoming_contrast` = 1.35:1, so they are faint but never invisible)
and that they measure at most 0.8× a finished row — the hierarchy has to be real,
not declared.  `verify_output.py` checks the same thing on the rendered file.

**Breaks if you change it.**  A per-row mean of ink pixels is the wrong measure
(GOTCHAS 33): the 75th percentile is used, otherwise a long label looks fainter
than a short one at the same colour and the check measures label length instead of
colour.

---

## 10. Cards are encoded to match the body, then joined with `-c copy`

**Decision.**  Intro/outro are rendered separately with the same encoder
settings (codec, GOP, size, fps, pixel format) as the body, and `concat` is a
demuxer copy.

**Why.**  A re-encode of the whole delivery would mean 1 h 44 min of encoding
for 17 seconds of cards, and a second generation of compression artefacts on
text-crisp 1080p25.  With matching stream parameters the join is instant and
lossless, and the cards can be re-made and re-joined in seconds when the wording
changes (which it did: "урок" → "выпуск", title wrap).

**Breaks if you change it.**  Different GOP or pixel format between cards and
body makes the copy produce a file that plays with a hiccup at the joins, or a
player that refuses to seek.  That is why `style.json/encode/gop` applies to all
three renders.

---

## 11. VAAPI on the encoder card, CPU fallback

**Decision.**  `h264_vaapi` on `/dev/dri/renderD128` (Sapphire RX 9070),
`extra_hw_frames 16` as an *input* option, `scripts/gpu_free.py` consulted
first, CPU `libx264` fallback if VAAPI errors.

**Why.**  GPU encode ran 6238 s of 1080p25 out in ~21 min (~5x realtime) while
CPU `libx264 -preset veryfast` on 16 threads took ~50 min for the same file, and
the two cards are not interchangeable: renderD129 runs the llama.cpp models, so
encoding must not fight it for the media engine.  `extra_hw_frames` before `-i`
matters: after `-i` it is ignored, the upload pool overflows and you get
"Hardware frame pool exhausted" or EINVAL on `vp9_vaapi`.

**Breaks if you change it.**  `vp9_vaapi` on this driver fails with EINVAL when
the card is under load while `h264_vaapi` still works (GOTCHAS #8) — so the
default codec is h264.  QP 30 (`--preset draft`) smears 15 px dashboard text in
motion; draft is for checking layout, never for delivery.

---

## 12. Legibility is tested numerically, because the operator cannot see

**Decision.**  `probe_dashboard.py` (before rendering) and
`verify_output.py` (after) assert corners, alpha, contrast, OCR readability,
rail growth, panel gating and A/V sync, all as numbers.

**Why.**  This pipeline is run by an agent that cannot look at a frame, and by a
person who does not want to watch 104 minutes to find one bad overlay.  Every
visual property that matters has been turned into something measurable: rounded
corners (transparent pixels in the corner squares), translucency (effective alpha
from a clean patch), contrast (glyphs vs the plate they sit on, on two
backgrounds), legibility (tesseract reads all 22 labels), progress (rail width
grows), gating (panel absent in a hidden range).

**Breaks if you change it.**  Skipping the probe costs a 21-minute render per
mistake; skipping `verify_output.py` costs discovering a 16 s A/V drift after you
have uploaded the file.

---

## 15. The panel clock shows H:MM:SS / H:MM:SS

**Decision.**  The running clock and the total next to it are both `H:MM:SS`,
separated by a 1 px divider; the slot reserved for the elapsed part is measured
at the widest value the clock will ever print, so the divider never moves while
the seconds tick.

**Why.**  It used to print `104:12 / 1:43:58`: two numbers in two different
formats side by side read as unrelated quantities, and a viewer has to work out
which is which.  `fmt_tc()` now always emits hours, which also means a 2-minute
test render shows `0:01:54` rather than `1:54` — the same shape as the real
delivery, so the smoke test actually tests the layout.

**Breaks if you change it.**  `TC_EXPR` (an ffmpeg `eif` expansion) and `fmt_tc()`
(Python) must produce the same shape; they live in different languages, so
`verify_output.py` checks the rendered frame with a regex for `H:MM:SS / H:MM:SS`
rather than trusting either one.

---

## 16. Manrope for text, DejaVu for the one glyph Manrope lacks

**Decision.**  Panel and card text is Manrope (Semibold for emphasis, Medium for
body), vendored in `fonts/` with `fonts/OFL.txt`.  `fonts.tick` points at DejaVu
Sans Bold for the ✓ only.

**Why.**  DejaVu Sans is a 2001 bitmap-era UI face: at 15 px in a panel that is
the first thing you look at, its even widths and loose spacing read as a terminal
listing.  Manrope is a geometric grotesque with full Cyrillic and tabular
numerals, and it is OFL-licensed, so it can be committed rather than installed.
Manrope has no U+2713, and pulling the tick from DejaVu costs one font entry and
keeps every other glyph in one typeface.

**Breaks if you change it.**  Set `fonts.tick` to Manrope and the tick renders as
a blank box; draw the tick as a `\u2713` escape sequence in the filter text and
`drawtext` prints the six literal characters `\u2713` instead — the glyph has to
be the actual character in the filter file (it is read from `dashboard.tick_glyph`
in `style.json`).  Both are silent: the render succeeds either way.

---

## 13. Style, gates and delivery live in one JSON

**Decision.**  `edit/style.json` holds palette, geometry, plate parameters, gate
thresholds, card copy, transitions, audio chain, encode and delivery parameters;
scripts read it with fallbacks.

**Why.**  The next episode must look like this one.  A new video should only
have to change `edit/topics.json` (video id, topics, titles, and which topics are
marked `recap`).  Anything that needs re-measuring per episode is a bug in this
design — which is why `row_h` is a starting pitch that adapts itself and why
labels are measured and wrapped instead of hand-trimmed.

The boundary between style and content is drawn by consequence, not by taste:
whatever belongs to *this* lecture lives in `edit/`, next to the data it describes.
`cards.recap_pick` used to live here, and after a topic was deleted it silently
selected the wrong topics and one recap line short (GOTCHAS #32).

**Breaks if you change it.**  A threshold that only exists as a constant inside
a script gets forgotten when the style is retuned for episode 2.  That was true
of the gate thresholds until now, which is why `panel_gates.py` reads them from
`style.json/dashboard` and keeps the old values as defaults.

## 14. Cuts select frame numbers, and verification counts frames

**Decision.**  `render.py` selects video with `between(n, first_frame,
last_frame)` instead of `between(t, start, end)`, refuses to render unless
ffprobe confirms the source is constant-frame-rate from PTS 0, and
`verify_output.py` checks the produced frame counts against the plan.

**Why.**  Time-based selection compares a double derived from a frame's
rational timestamp with a decimal constant and has no tolerance, so the frame
sitting exactly on a boundary is dropped about once every six cuts.  Episode 1
lost 52 frames that way — 2.08 s — and nothing in the old check list noticed,
because a container reports the duration of its *longest* track and the audio
track was exactly the planned length.  The defect was audio sliding away from
the picture, growing linearly to two seconds by the end: a lecture edit that
passes every duration check and is still wrong.

**Breaks if you change it.**  Frame-number selection is only equivalent to
seconds if the source is CFR with the first frame at PTS 0, which
`assert_cfr()` verifies rather than assumes; a variable-frame-rate screen
recording needs the seconds form back.  And a verifier that re-states the
numbers it is supposed to check has stopped checking them: the panel geometry
used to be copy-pasted into `verify_output.py`, which is why it kept measuring
the bottom strip after the dashboard moved to the right column.

---

## 18. The YouTube description is generated from the edit, not written

**Decision.**  `scripts/make_description.py` builds the upload description from
`edit/topics_edited.json` and `style.json/publish`: the topic list with
timestamps, the AI credit line, the links (Telegram, course materials, GitHub),
then duration and what was cut.  Descriptions are never typed by hand.

**Why.**  Two failure modes this removes:

- *Wrong timestamps.*  The uploaded file is ~338 s shorter than the source.  A
  description written from source seconds points at the wrong minute of the
  uploaded video — and it looks perfectly plausible while doing so.  The
  generator reads the edited timeline, the same one the dashboard draws, so the
  two cannot disagree.
- *Three lists that drift.*  The panel, the outro recap and the description all
  enumerate the topics.  Written separately, they drift the first time a topic is
  renamed or deleted.  Derived from `edit/topics.json`, agreement is the only
  possible outcome; the script also reports how many recap rows appear in the
  list, so a recap that silently dropped out becomes visible.

Links are a key → URL map with an explicit order.  An empty value prints as a
visible placeholder instead of being skipped, so "we forgot the Telegram link"
becomes a line in the description rather than an absent section nobody notices.
The script refuses to emit more than YouTube's 10 000 characters.

**Breaks if you change it.**  Hand-written timestamps are the bug this exists to
prevent.  And dropping the placeholder for missing links turns a configuration
gap into a content gap.

---

## 19. The edited episode replaces the lesson; the source recording survives

**Decision.**  Upload the edited episode **unlisted**, into the **same playlist**
as the source lesson, and set the **original to private/unlisted — never delete
it** (`style.json/publish.visibility`, `publish.keep_original`).

**Why.**  Unlisted because an edited cut is a reviewable deliverable, not a public
release: no default discoverability, but anyone with the link can watch it.  The
same playlist because a course is an ordering — a replacement that lands in a
different playlist leaves two competing copies of one lesson in two orders.  The
source is kept because it is the only copy of the unedited take and the raw
material for every future re-cut (new topic map, new panel style, shorter edit);
deleting it makes the episode irreproducible and the pipeline a one-shot.

**Breaks if you change it.**  Public-by-default publishes unreviewed cuts.
Deleting the source means a style fix later requires re-downloading and re-analysing
from a platform that rate-limits (GOTCHAS 21) and may take the video down.

## 20. Credit line: grey roman prefix + slanted blue link, drawn as two pieces

A URL in the same grey as the prefix is one smear — nothing separates "what this
is" from "where to go".  The line is therefore two `drawtext` calls: grey roman
prefix, blue italic URL, `footer_gap` pixels (28) of empty plate between them
rather than spaces typed into the string (measured as a run of blank columns:
32 px).  The link gets its own shape and hue because it is the actionable part.
Numbers: prefix B−R = 17 (neutral), URL B−R = 77 (gate 40), slant 11.1°, with
the roman prefix measured by the same code as a control at +0.1°.

The italic was not downloaded — Manrope has no italics at all upstream.  It was
cut from the outlines (`scripts/make_italic_font.py`, 11° shear) and the result
is committed (`fonts/Manrope-Medium-Italic.ttf`, OFL), so a clone renders
immediately while the script stays the file's reason and can rebuild it.

**Breaks if you change it.**  One `drawtext` for the whole line loses the
italic silently — only the colour survives in the frame.  A gap made of spaces
cannot be measured.  A grey URL stops being a link by the metric that matters
(B−R 17 is the plate's own blue).

## 21. The description is generated from the edit's own files and passes through `--publish`

Twenty-two timestamps typed by hand are wrong about themselves: the chapter times
belong to the **edited** timeline, and the source is 338 seconds longer (GOTCHAS
40).  `make_description.py` builds the description from `topics_edited.json` and
takes links from `publish.links`.  The panel, the Recap and the description all
derive from one `topics.json`, so their agreement is the only possible outcome
rather than something a run has to reconcile.

An empty link prints as a visible placeholder so it cannot be forgotten; the
same script with `--publish` drops those lines before uploading, because the
placeholder is addressed to the human checking the episode, not to the viewer.
It prints what it dropped, and never drops the links section silently when no
real link remains.

**Breaks if you change it.**  Editing the description by hand eventually leaves
source-timeline timestamps under an edited video.  Uploading a description full
of placeholders ships text the viewer can neither fill in nor ignore.

## 22. One repo, many episodes: code and look are shared, data is per episode

A second episode cannot share `work/`, `edit/` or `render/`: re-cutting episode
two would rewrite episode one's `cuts.json`, its panel gates, its plate and its
`final.mp4` -- and episode one is already published, so the damage is silent
(GOTCHAS 46).  What *is* shared is the look and the code: fonts, `style.json`,
every script.  So the split follows that line, not the "one project folder per
video" instinct that would duplicate the fonts and let the two styles drift.

```
style.json  fonts/  scripts/  docs/        shared
episodes/<name>/{source,work,edit,render,logs}   per episode
```

`scripts/project.py` is the only thing that knows this layout: every script
calls `PR.edit()/PR.work()/PR.source()/PR.render()`.  The active episode comes
from `episode.txt` and `VIDPROJ_EPISODE` overrides it; `--episode <name>` sets
that variable and re-execs, which sounds like a wart and is the point -- the
panel geometry is module-level, so choosing an episode after import would
render the wrong frame with the right log line.

An episode may carry `edit/style.json` deep-merged over the root style.  That
is deliberately narrow: geometry for a different source layout, never colours
or fonts, which are the thing the whole channel is supposed to keep constant.

**Breaks if you change it.**  A script that builds its own path from `ROOT`
works until it writes into another episode.  A per-episode copy of the fonts or
the palette is the drift you will not notice until a viewer does.

## 23. A topic row is an argument, and the panel decides how many fit

The side panel is a table of contents drawn at 15 px.  Its plate has ~790 px of
row space, so 15 px labels survive down to a 29 px row: **27 rows is the
practical ceiling**, and `dashboard_layout` now refuses to go below 22 px
instead of drawing off the bottom of the frame (GOTCHAS 45).

That ceiling is a content rule, not a cosmetic one.  A 2 h 32 min lecture
invites 40 blocks; the ones that survive to 25 are the ones that carry a
conclusion, and adjacent blocks belonging to one argument get merged -- "CSV
carries no types" with "it carries no constraints", "the file is correct" with
"the data may not be", schema-on-read with the digression that illustrates it.
A one-sentence mention of Parquet gets no row.  The merge decisions are written
into `topics.json/_granularity` so the next episode inherits the reasoning
rather than re-deriving it from the row count.

**Breaks if you change it.**  More rows than the ceiling shrinks every label
toward 11 px; fewer rows than the lecture has arguments turns the panel back
into a file listing.  Both read as "the panel is fine" on a single frame, which
is why the row count is checked at layout time rather than by eye.

## 24. Zero-shot voice cloning redub runs natively through `llama-swap` (`libmtmd`, no PyTorch)

To produce an experimental version of a lecture with cleaned-up speech (filler
words, stumbles and repetitions removed by an LLM) spoken in the author's own
voice, the obvious path is a separate Python/PyTorch stack (F5-TTS or XTTS).
On an AMD RDNA4 (`gfx1201`) host that path pulls in a multi-gigabyte ROCm
PyTorch wheel and competes with `llama-swap` for VRAM.

Modern `llama.cpp` (`libmtmd`) runs top zero-shot voice-cloning TTS models
natively in GGUF (`VoxCPM2` 2B + LocDiT flow-matching + 48 kHz AudioVAE,
`Fish Audio S2 Pro` 4B + 44.1 kHz DAC, and `Qwen3-TTS-12Hz-1.7B-Base` 24 kHz)
and exposes them on `POST /v1/audio/speech` and `POST /tts` with
`speaker_ref_b64` and `speaker_ref_text`.  Registering those models in
`/home/timoti/llama-swap/config.yml` on the Sapphire RX 9070 (HIP0) lets the
matrix router keep the 27B editor LLM on Gigabyte (HIP1) and the voice-cloning
TTS model on Sapphire (HIP0) simultaneously.  `scripts/redub_voice.py` drives
the entire loop (Parakeet-Ultra ASR on `:8002` → Qwen3.8-27B editorial polish on
`:8080/v1/chat/completions` → VoxCPM2/S2-Pro voice cloning on
`:8080/v1/audio/speech` → round-trip STT & spectral/F0 verification → time-slot
fitting and FFmpeg mux).

**Breaks if you change it.**  Unaligned full-text TTS drifts minutes away from
what the lecturer draws on screen; windowing the edited timeline into 10–16 s
pause-snapped slots and bounding `atempo` to `0.90..1.25` keeps every sentence
locked to its visual demonstration and dashboard row.

## 25. The topic list has no card behind it: state lives in a 2 px bar, not in a colour

The panel used to be written on a rounded, translucent plate. It was the right
answer to a real problem (light text needs something to sit on), but at 290 x 896
px it read as one large grey rectangle floating over a hand-drawn lecture: the
eye went to the card, not to the drawing, and the card hid 260 x 896 px of the
frame for the whole episode.

The bare layout replaces both the card and the three-colour row hierarchy:

```
timecode  |  topic label                       0:04:16  Пустые значения
          |  ▁▁▁▁▁▁▁▁▁▁  (2 px bar under the label)
```

* **No backdrop.**  One label colour for every row, by request: `0x102a43`, a dark
  slate that measures 13.3:1 on the Paint canvas (244) and 11.7:1 on a busy test
  pattern.  A 1 px white halo (`@0.42`, `fonts`-independent) keeps thin stems
  resolvable where the video behind the column goes dark, and it vanishes on a
  light background because it is nearly the page colour.
* **The bar is the state model.**  Empty (track only) = not reached, partially
  filled = playing now, full = finished.  The current row is also bold; colour
  never changes.  The bar spans the label column, not the label's own width, so
  "half filled" means the same number of pixels on every line.
* **A timecode per row.**  `0:04:16` to the left of the label, right-aligned on a
  column whose width is measured from the episode's longest timecode, so the
  column does not shift when a topic crosses the hour mark.
* **Empty bars must be visible but quiet.**  Track alpha is 0.22: an unreached
  row reads as a rail, not as a table rule.  At 0.55 the whole column read as a
  ruled table again.

`dashboard.plate: true` still selects the old layout: a future episode recorded
over a bright slide deck may genuinely need a backdrop, and the plated path is
kept and still probed.

**Breaks if you change it.**  A mid-tone label colour cannot work here: it fails
on the white canvas and on dark video at the same time.  Measured alternative was
white text, which disappears on the canvas (1.1:1).  The probe (`probe_dashboard.py`
`bare_main`) measures label contrast, per-row OCR **including the timecode**, and
the three bar states; `verify_output.py` measures the same bars on the rendered
file and requires done = 1.00, current = 0.10..0.95, upcoming = 0.00.

## 26. The redub keeps the voice at natural pace and warps the *picture* instead

Cleaning filler words and stumbles out of a lecture transcript makes each
sentence 20–35 % shorter.  Fitting that shorter sentence into the original video
slot has two failure modes, both measured here:

* **pad the audio to the slot** — the first attempt.  Sentences ended 3–6 s
  before the next visual, so the result sounded like a lecture with the sound
  drifting away from the picture: "слишком большие паузы".
* **speed the voice up to the slot** — the second attempt.  `atempo` beyond ~1.1
  turns a calm lecturer into a fast-forward reader.

What the pipeline does now is the third option: the voice stays at **1.0× (0.96
with `--pace`)**, each clip is trimmed and its internal pauses are compacted to
160 ms, and the **video slice is warped** to the clip's length
(`setpts = new/old`).  Screen recordings of an editor are almost static, so a
mild warp is invisible while the speech is exactly as unhurried as it was
recorded.

Two bounds keep it honest: `--max-warp 1.45` is the fastest the picture may ever
play, and `--max-pad 1.1` is the longest extra breath added to a short clip
instead of warping further.  Measured on the first 180 s of episode 2: video warp
0.83–1.71× (median 1.27), longest silence 1.3 s, total 180 s → 147 s.

**Breaks if you change it.**  Removing `--max-warp` brings back 3× segments that
read as fast-forward; removing `--max-pad` brings back multi-second holes.  Both
are visible per segment in `edit/redub_report.json` (`video_speedup`), and the
longest silence is measurable from `render/audio_redub.wav`.

## 27. The timecode column is typeset, not typed

A list of start times is a *table*, and a table needs a fixed cell width.  In a
proportional face `1` is narrower than `0`, so `0:04:16` and `0:10:08` are
different widths (measured 47.2 px vs 49.8 px at 14 px) and the column is ragged
on both edges — the digits never line up and the colons do not stack.

So the column is set in a real monospace face, bundled with the project
(`fonts/DejaVuSansMono.ttf`, Bitstream Vera licence, `fonts/DejaVu-LICENSE.txt`)
rather than borrowed from the system, because a clone must render the same
numbers on any machine.  The hour field is zero-padded (`00:04:16`) so every
string is eight characters, and the column width is measured from the widest
value the episode can print.  Result: one width for all rows (67.38 px
measured), straight edges, colons in a vertical line.

The header is deliberately *not* part of the table: it is a running timer, so it
keeps the proportional face, keeps `H:MM:SS` without padding, and shows no total
duration (`dashboard.show_total: false`) — elapsed and total side by side read as
one broken number.

**Breaks if you change it.**  A proportional face or an unpadded hour re-creates
the ragged edge; keeping `show_total` true puts two clock-shaped numbers in the
header again and the reader cannot tell which is which.

## 28. The topic column disappears where the lecturer uses that part of the screen

The panel is not a permanent overlay: `panel_gates.py` measures what is drawn in
its rectangle and switches it off there, because covering a diagram the lecturer
is explaining is worse than having no table of contents for a minute.

Measured on the finished episodes: episode 1 hides 422 s of 6239 (6.8 %),
episode 2 hides 669 s of 8365 (8.0 %) — the longest stretches being 4:50 and 4:24
over the image viewer and the media player in episode 2.

Occupancy needs **activity**, not just content: a browser window left open in the
right column is full of structure and completely still, and the first version of
this gate switched the panel off for the last 39 minutes of episode 1 because of
it (44.3 % of the episode).  The rule is now `structure > threshold` AND
(`motion within +-15 s` OR `structure > 25 %`), so an idle window gets covered
while a full photo or player still does not.

This is the intended behaviour, not a rendering bug, and the numbers are written
into `edit/panel_gates.json` for every episode.  `dashboard.visible_ink_share`
(`0.02` = 2 % structure) is the dial; setting it to `1.0` — or deleting
`panel_gates.json`, which `render.py` reads as "always draw" — gives a permanent
panel at the cost of covering the lecturer.

## 29. A second episode is a config, not a port — and the third one proved it

Episode 3 (`COodX6vSpk4`, metadata and ETL vs ELT) needed exactly two things that
were not already in the tree: `edit/topics.json` (27 rows, each with an anchor)
and `episode.txt`.  Everything else — download, analysis, cut plan, gates, audit,
render, verify, description — ran unchanged, because all of it resolves paths
through `scripts/project.py` and all of the look comes from `style.json`.

What did change is a tuning value, and it changed for a measured reason: the
gate's "dense structure stays hidden even when still" rule was protecting an
open Paint dialog for 41 minutes (48 % of the episode).  Pictures and UI chrome
separate cleanly on luminance spread (255 vs 36), so the rule now reads
`structure > 25 % AND spread > 90` (GOTCHAS 59).

Numbers for the three finished episodes, same pipeline, same look:

| episode | source | edited | cuts | panel hidden |
|---|---|---|---|---|
| 01-etl | 1:49:37 | 1:43:01 | 413 | 6.8 % |
| 02-formats | 2:32:05 | 2:19:25 | 833 | 5.1 % |
| 03-metadata | 1:48:39 | 1:44:01 | 360 | 7.7 % |

**Breaks if you change it.**  A new episode that carries its own copy of the
scripts or the fonts stops being a config.  The only per-episode file that may
override the look is `episodes/<name>/edit/style.json`, and only for geometry.

## 30. Four episodes, one pipeline: what actually varies

Episode 4 (`Jq4okBuSznc`, requirements and mapping documents) again needed only
`edit/topics.json` and `episode.txt`.  What the four episodes have cost so far is
a small set of per-recording numbers, and every one of them is measured rather
than guessed:

| episode | source | edited | cuts | topics | panel hidden |
|---|---|---|---|---|---|
| 01-etl | 1:49:37 | 1:43:01 | 413 | 22 | 6.8 % |
| 02-formats | 2:32:05 | 2:19:25 | 833 | 25 | 5.1 % |
| 03-metadata | 1:48:39 | 1:44:01 | 360 | 27 | 7.7 % |
| 04-docs | 1:52:14 | 1:46:18 | 478 | 27 | 19.1 % |

Episode 4 hides the panel five times more than the others: the lecturer shows
Google Cloud console pages in that column (a static marketing page with "Sign in"
buttons is structure without motion, and it is not dense enough for the picture
lock).  The rule is unchanged and still right — content the lecturer is showing
is not covered — but the number is a property of the recording, not of the style,
which is why it is recorded per episode instead of being tuned globally.

Two checker bugs came out of this episode and are fixed for all of them: the
probe measured through the episode's own gate windows (GOTCHAS 61) and treaten a
hyphenated label as one token (GOTCHAS 62).

**Breaks if you change it.**  A global "hide 5 % of every episode" target would
have covered the console pages in this one.  The gate threshold moves only with a
measurement, never with a desired percentage.

## 31. Eight episodes: the look is fixed, the numbers are the recording's

| episode | source | edited | cuts | topics | contents card |
|---|---|---|---|---|---|
| 01-etl | 1080p 1:49:37 | 1:43:01 | 413 | 22 | 22/22 rows |
| 02-formats | 1080p 2:32:05 | 2:19:25 | 833 | 25 | 25/25 rows |
| 03-metadata | 1080p 1:48:39 | 1:44:01 | 360 | 27 | 27/27 rows |
| 04-docs | 1080p 1:52:14 | 1:46:18 | 478 | 27 | 27/27 rows |
| 05-architecture | **720p** 2:04:09 | 1:56:56 | 486 | 27 | 27/27 rows |
| 06-load | 1080p 1:47:24 | 1:40:11 | 463 | 20 | 20/20 rows |
| 07-streaming | 1080p 1:17:30 | 1:13:33 | 279 | 20 | 20/20 rows |
| 08-vm | 1080p 2:31:21 | 2:19:33 | 605 | 27 | 27/27 rows |

All eight are in the card layout (DECISIONS 32); the "hidden" column of an older
version of this table described the side column that no longer exists.

Episode 5 is the first one where two things the pipeline took for granted stopped
being true, and both are now handled by measurement rather than by assumption:

* **the source is 1280×720** (YouTube has no 1080p for it).  The deliverable stays
  1920×1080 and the source is upscaled once, inside the cut filter, so the cards
  and the panel are drawn 1:1 and the series keeps one frame size;
* **the panel is hidden 63.8 % of the episode**, because the lecturer works in a
  full-screen spreadsheet — the mapping document itself — for most of the lecture.
  The gate is doing its job; a panel that covered the document he is reading would
  be worse than a panel that is often absent.

The one thing that did *not* change is the look: same colours, same rows, same
bars, same cards, same timing.  Five recordings, five very different shapes of
work on screen, one appearance.

**Breaks if you change it.**  A fixed "hide about 5 %" target would have put the
panel on top of the spreadsheet in episode 5.  Frame size is normalised in one
place (the cut filter); adding a second scale anywhere else would soften the
image twice and desynchronise the frame count from the plan.

## 32. The table of contents is a card, not a column

Five episodes of a side column made the case against it. Episodes 1 and 2 hid the
panel 5–7 % of the time, episode 4 hid it 19 % (Google Cloud console pages on
screen), episode 5 hid it **64 %** (a full-screen spreadsheet — the mapping
document being discussed). A table of contents that is absent a third of the
time, and that competes with the recording when present, is not doing its job.

So the contents moved to where the viewer can actually read it: a **card between
the intro and the lecture**, 7 seconds, same background, same fonts, same accent
rule as the two cards around it, one row per topic as `HH:MM:SS  title`. The
lecture itself is now shown clean — no panel, no clock, no progress bars
(`dashboard.enabled: false`).

The cost is real and accepted: the TOC is available once, not throughout. The
benefit is that the recording is never covered, nothing has to be gated on or
off, and the episode reads as three pieces of one design instead of a video with
an overlay.

`panel_gates.py`, `probe_dashboard.py`, the plated layout and `make_plate.py` are
all still in the tree and still work with `dashboard.enabled: true`; the column
remains available for a recording where it is genuinely useful.

**Breaks if you change it.** Row count is now a layout constraint, not a taste:
the card fits 27 rows at 20 px and 22 at 24 px, and below ~15 px the titles stop
being readable, which `verify_output.py` measures row by row through OCR.

## 33. Episodes 9–11: dense lists, short labels, and the demo-lecture silence floor

Three episodes arrived with layouts the first eight never exercised, and each
exposed a different assumption:

**Dense lists.** Episode 9 has 23 topics, episode 10 has 26, episode 11 has 27.
The agenda card and the condensed outro both sized their item font at a fixed
34 px, so at 26 rows the lines overlapped into an unreadable stack. Both
renderers now scale the item font with the row step —
`f_it = font(FONT_R, min(34, max(18, int(step * 0.82))))` — and the condensed
outro centres each row on its own step. A 26-row agenda renders at 22 px and a
27-row one at 20 px, both still legible; the floor of 18 px is where the titles
stop being readable, which is also where `verify_output.py` starts failing rows.

**Short labels in `readable()`.** The contents-card check demanded one token of
5+ characters per row. "Год: 2018 или 2019" has none — its longest token is
"2018" — so a row tesseract read perfectly was reported unreadable. The check
now falls back to "at least two distinct 4-char tokens came back intact", which
is the same evidence a human uses on a row like that.

**The demo-lecture silence floor.** Episode 10 is a shell demo: 30.5 minutes of
detected silence in an 80-minute recording, mostly sub-2-second pauses between
commands. The default `--over 0.70` cut 18.5 % of it and left the lecture
choppy; `--over 3.0` cut 8 % and reads naturally. The loudness guard then had
to be raised to the recording's own median (`--edge-max-db -36.7`) because the
recording is quiet (median −36.7 dB) and the default −30 dB guard rejected
nothing while verify still caught one audible splice. Lesson recorded in
`docs/PLAYLIST.md`: for demo-heavy lectures tune `--over` first, then set
`--edge-max-db` to the measured median, and let `verify_output.py` be the gate.

## 34. Episode 12: drawtext cannot print a percent sign, and the TTS GPU can lose its device

Two failures that neither the eight earlier episodes nor the verification gate
had met before:

**The dropped contents row.** Episode 12 has a topic titled "Интерпретаторы:
%python, %java". ffmpeg's `drawtext` expands `%{...}` and rejects every other
`%` with "Stray %" — and when it rejects one, it drops the *whole* drawtext
line, so the row rendered with its timecode and no title. Neither `\%` nor `%%`
rescues it (measured: both still error). There is no escape that prints a
literal percent, so the rule is now: titles avoid `%`; `esc()` prints a warning
when it sees one, and `verify_output.py`'s row-by-row OCR read-back is what
actually catches the drop. The title was renamed to "Интерпретаторы: python,
java, sql".

**ErrorDeviceLost.** The speech-studio TTS server died mid-episode with
"vk::Queue::submit: ErrorDeviceLost" — the Vulkan device behind the higgs voice
was lost (a GPU reset, not a bad sentence). The fix is operational, not code:
restart the AppImage and re-run; the sentence cache (`tts/sent_lecteur2_*.wav`)
means only the missing sentences are re-synthesised.
