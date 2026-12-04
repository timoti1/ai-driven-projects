# Runbook: the whole playlist, one episode at a time

How to take a raw lecture from the channel and produce the finished episode, in
the same shape every time:

```
0:00  intro card            7 s    lesson number + title        (cards.intro_dur)
0:07  contents card         7 s    every topic with its time    (cards.contents_dur)
0:14  the lecture                pauses cut, nothing drawn on it
  -10  outro card          10 s    recap + credit line           (cards.outro_dur)
```

Nothing is overlaid on the lecture itself: no side panel, no clock, no
progress bars (`dashboard.enabled: false`). The table of contents lives on the
contents card, so a viewer gets it once, at the start, and then an unobstructed
recording.

This file is the operator's runbook: run the steps in order, for one video at a
time, and do not start the next video until the current one passes every check
at the end.

Everything below runs from the working tree (default
`/media/timoti/Storage/Work/vidproj`). One episode = one folder under
`episodes/`; the code, the fonts, `style.json` and `docs/` are shared.

## Kickoff (paste this into a new session)

```
Работаем над монтажом курса LearnToCode. Рабочая папка:
/media/timoti/Storage/Work/vidproj

Прочитай docs/PLAYLIST.md и работай строго по нему, шаг за шагом (S1…S12),
эпизод за эпизодом, начиная со следующего несделанного. Один эпизод доводи до
«verify: all checks passed» и коммита, только потом бери следующий.

Ориентиры:
- готовые эпизоды: episodes/01-etl … episodes/05-architecture (не переделывать);
- состояние каждого — в таблице «State» в docs/PLAYLIST.md;
- следующий по плану — «Теоретическая часть - 06» (видео kzGT98AixjY);
- справочники, если нужно глубже: docs/GOTCHAS.md (ловушки с замерами),
  docs/DECISIONS.md (почему так), docs/STYLE_GUIDE.md, docs/PIPELINE.md.
```

That is the whole handover: `PLAYLIST.md` names the working tree, the state, the
next video, every command, the acceptance numbers and the fix for each failure
mode. The other documents are reference material it points at, not prerequisites.



---

## 0. Once per session

```bash
cd /media/timoti/Storage/Work/vidproj
ls .venv/bin/python                     # the venv exists
ffmpeg -hide_banner -encoders | grep -c vaapi   # GPU encode available
df -h /media/timoti/Storage | tail -1   # ~350 GB free per 6 episodes
```

Check the GPU is free before a render (`scripts/gpu_free.py`): the encode is
pinned to `/dev/dri/renderD128` (`style.json/encode.vaapi_device`).

---

## 1. Which video is next

The playlist the course lives in is **Data Engineering**
(`PLV2O4b4dPlrReWf-2TUY39UF9GR3x0zCw`). Episode numbers come from the lecture
titles ("Теоретическая часть - 05"), not from the playlist order.

```bash
.venv/bin/yt-dlp -4 --flat-playlist \
  --print "%(id)s | %(duration)s | %(title)s" \
  "https://www.youtube.com/@LearnToCode/videos" | grep -i "Теоретическая"
```

This series is the **Теоретическая часть** lectures; the Практическая часть
recordings are a separate series and are not cut by this runbook.

Take the next number that has no `episodes/<NN-slug>/` folder yet. Pick a short
slug from the topic: `01-etl`, `02-formats`, `03-metadata`, `04-docs`,
`05-architecture`, `06-load`, `07-streaming`, `08-vm`, …

State:

* **01-etl … 05-architecture are all rebuilt in the card layout**
  (intro → contents → lecture → outro) and verified.  Their `edit/` and `work/`
  are complete, so a rebuild is S7–S9 only — no analysis, no topic map, no new
  cuts.

  | episode | edited | final | frames | contents rows |
  |---|---|---|---|---|
  | 01-etl | 1:43:01 | 1:44:22 | 156 564 | 22/22 |
  | 02-formats | 2:19:25 | 2:19:49 | 209 724 | 25/25 |
  | 03-metadata | 1:44:01 | 1:44:25 | 156 632 | 27/27 |
  | 04-docs | 1:46:18 | 1:46:25 | 159 614 | 27/27 |
  | 05-architecture | 1:56:56 | 1:57:03 | 175 586 | 27/27 |

* Not started: **06** (`kzGT98AixjY`, 1:47:25), then 07 (`VTmKAkoJDDQ`,
  1:17:30) and 08 (`jw-KUIvEz90`, 2:31:21).

---

## 2. The per-episode loop

Do these in order (S1 … S12). Every step writes into `episodes/<EP>/`, and
`episode.txt` decides which episode the scripts see; `VIDPROJ_EPISODE=<EP>`
overrides it per command, which is what the commands below use.

### S1 — start the episode

```bash
EP=06-load                       # <NN>-<slug>
ID=<youtube id>
mkdir -p episodes/$EP/{source,work,edit,render,logs}
echo $EP > episode.txt
```

### S2 — download the source

```bash
.venv/bin/yt-dlp -4 -f "bv[ext=mp4][height<=1080]+ba[ext=m4a]/b" \
  --merge-output-format mp4 --write-info-json \
  --write-subs --write-auto-subs --sub-langs "ru,ru-orig,ru.*" \
  -o "episodes/$EP/source/%(id)s.%(ext)s" \
  "https://www.youtube.com/watch?v=$ID"
```

`height<=1080` matters: not every upload has 1080p (episode 5 is 1280x720 only).
`render.py` upscales to 1920x1080 once, inside the cut filter, so the cards and
the panel geometry stay authored in one frame.

Check: `ffprobe` reports one video stream and `source/<ID>.ru.vtt` exists.

### S3 — analysis

```bash
scripts/analyze_episode.sh $EP
grep -E "FAILED" episodes/$EP/logs/analyze_*.txt      # must print nothing
cat /tmp/… ; ls episodes/$EP/work                      # speech.json, rms.npy,
                                                       # silence_raw.txt,
                                                       # thumbs2fps.npy, …
```

Five to ten minutes. A failed step names its log; re-run only that step
(`scripts/analyze_episode.sh` overwrites only what it writes).

### S4 — the topic map (the only editorial work)

```bash
VIDPROJ_EPISODE=$EP .venv/bin/python scripts/dump_transcript.py
less episodes/$EP/work/transcript.txt
```

Then write `episodes/$EP/edit/topics.json`. Rules, all of them load-bearing:

* **One row = one argument**, not one window. Name the claim made in the row's
  own time range ("Трансформации не для отчёта"), never the file on screen.
* **22–27 rows.** The contents card fits 27 at its smallest; below ~20 the
  lecture was chopped too coarsely. Merge neighbours that belong to one
  argument instead of adding rows (`_granularity` in the file explains why).
* **Every row carries an `anchor`** — a word really spoken inside its window.
  `audit_titles.py` proves it; without it the run fails.
* `title` ≤ 40 characters (contents card + outro recap), `short` ≤ 18.
* `t` is in **source seconds**; `build_plan.py` snaps it to a real speech gap
  within `snap` seconds.
* `recap: true` on 12–14 rows only: that is the outro list, not a second TOC.
* Sector vocabulary stays in English (CSV, JSON, ETL, BigQuery, staging,
  star schema); anchor words may be any word the lecturer actually said.

### S5 — the cut plan

```bash
VIDPROJ_EPISODE=$EP .venv/bin/python scripts/build_plan.py
```

Read `edit/stats.json`: `removed_pct` is normally **4–8 %**. Much less means the
silence map is wrong; much more means the thresholds are cutting speech.

`skipped_loud_edge` / `skipped_merge_loud` are allowed and expected — those are
splices refused because something audible sat inside the interval. A splice is
only made when everything being deleted is room tone (GOTCHAS 64).

### S6 — do the rows match the recording?

```bash
VIDPROJ_EPISODE=$EP .venv/bin/python scripts/audit_titles.py
```

Must end with `ok: every row's anchor is spoken in its own window`. A `FAIL` row
names the anchor that is missing: move the boundary, or pick a word that is
actually said there (the transcript is the source of truth, not the intent).

### S7 — the cards (fast, before the long encode)

```bash
VIDPROJ_EPISODE=$EP .venv/bin/python scripts/render.py --only intro,contents,outro
ffmpeg -y -v error -ss 3 -i episodes/$EP/render/contents.mp4 -frames:v 1 \
  -update 1 /tmp/contents.png          # look at it once
```

The contents card prints its own numbers (`N rows, pitch …, title … px, last
row y=…`). All rows must land above `cards.contents_bottom` (1000 px) and the
font must not fall below ~15 px — if it does, the topic count is too high.

### S8 — render the body

```bash
VIDPROJ_EPISODE=$EP .venv/bin/python scripts/render.py
```

`content` is the lecture with the pauses cut and **nothing drawn on it**; then
`concat` joins intro + contents + content + outro with `-c copy`. Expect
6–10x real time on the Sapphire card: ~15–25 min for a two-hour lecture.

### S9 — verify (this is the gate)

```bash
VIDPROJ_EPISODE=$EP .venv/bin/python scripts/verify_output.py
```

Must print **`all checks passed`**. What it checks, in short: the frame size and
rate, the exact frame count against the plan, video vs audio length, the contents
card read back row by row through OCR, the intro headline, every outro recap
line, the credit line, and that nothing audible was cut. Typical failures and
their fixes are in §4 below.

### S10 — the delivery file (named like the lecture)

```bash
VIDPROJ_EPISODE=$EP .venv/bin/python scripts/make_delivery.py
```

`render/final.mp4` is a working name. The file that goes to YouTube carries the
name the lecture has on the channel, plus the edited length:

```
LearnToCode - Теоретическая часть - 03. Метаданные. Этапы ETL-процесса. Отличие ETL от ELT [монтаж 1ч44м].mp4
```

Built from `edit/topics.json` (`channel`, `lesson`, `title`) and the real
duration of `final.mp4`, so the `[монтаж …]` suffix cannot disagree with the
file. The name is sanitised for Windows/Samba and truncated to ext4's 255 **byte**
limit (a Cyrillic letter is two bytes — 160 characters can be 320 bytes).

The delivery copy is a **hardlink** when possible: the same inode under a second
name, no extra disk, and the checksum cannot drift from the master. `--copy`
forces a copy; `--dir /path` puts it elsewhere (e.g. a USB disk).

Do not rename `final.mp4` instead: `verify_output.py`, `make_description.py` and
`docs/` all use that name, and a rename breaks the next rebuild silently.

### S11 — description and thumbnail

```bash
VIDPROJ_EPISODE=$EP .venv/bin/python scripts/make_description.py --out episodes/$EP/work/desc.txt
VIDPROJ_EPISODE=$EP .venv/bin/python scripts/make_thumbnail.py
```

Both are generated, never written by hand: the timestamps must be the **edited**
timeline, and the description, the contents card and the outro all come from the
same `topics.json`. The thumbnail lands in `work/thumb.jpg`.

### S12 — bookkeeping (do not skip)

1. `cp episodes/$EP/edit/topics.json ../ai-driven-projects/video-editing/examples/topics.$EP.json`
2. Add a row to the episode table in `README.md` (source duration → edited).
3. Add a row to `docs/DECISIONS.md` §31 table (source, edited, cuts, topics).
4. Sync and push:
   ```bash
   cd /media/timoti/Storage/ai-driven-projects/video-editing
   cp -r /media/timoti/Storage/Work/vidproj/{scripts,docs,style.json,README.md} .
   cp /media/timoti/Storage/Work/vidproj/style.json config/style.example.json
   cd .. && git add -A && git commit -m "video-editing: episode $EP" && git push origin master
   ```

---

## 3. Acceptance numbers

A finished episode must satisfy all of these; anything else is "rendered", not
"done".

| | |
|---|---|
| `render/final.mp4` | 1920x1080, h264 + aac 48 kHz, `r_frame_rate` exactly 25/1 |
| duration | `edited + 7 + 7 + 10` seconds, within 2 s |
| frames | exactly `round(edited*25) + 7*25 + 7*25 + 10*25` |
| contents card | every row OCR-readable (`verify` section 3) |
| intro / outro | headline complete, every recap line readable |
| audio | nothing removed above the recording's median level |
| `edit/stats.json` | `removed_pct` between 4 and 8 % |
| delivery file | `render/<channel> - <lesson>. <title> [монтаж XчYYм].mp4` exists, same inode as `final.mp4` |

Reference runs (same code, same look):

| episode | source | edited | cuts | topics | verify |
|---|---|---|---|---|---|
| 01-etl | 1:49:37 | 1:43:01 | 413 | 22 | passed |
| 02-formats | 2:32:05 | 2:19:25 | 833 | 25 | passed |
| 03-metadata | 1:48:39 | 1:44:01 | 360 | 27 | passed |
| 04-docs | 1:52:14 | 1:46:18 | 478 | 27 | passed |
| 05-architecture | 2:04:09 (720p) | 1:56:56 | 486 | 27 | passed |

---

## 4. When a step fails

| symptom | cause | fix |
|---|---|---|
| `audit_titles: FAIL … anchor 'X' is not spoken` | boundary is in the wrong place, or the anchor was never said | move `t`, or anchor on a word from `work/transcript.txt` in that window |
| `verify: video has N frames, the plan says M` | source is not CFR, or a cut landed off the frame grid | `assert_cfr` says so; re-check `--fps` and that `build_plan` snapped the cuts |
| `verify: removed material reaches −XX dB` | a splice swallowed audible material | already guarded in `build_plan` (whole interval + merged intervals); if it still appears, lower `--edge-max-db` and re-run S5–S9 |
| `verify: contents card: N of M rows missing` | font too small, or titles too long for one line | fewer rows, shorter `title`, or raise `cards.contents_bottom` |
| `verify: outro recap: N of M lines unreadable` | more than ~14 recap rows | `recap: true` on 12–14 rows only |
| `probe/verify: clock/rows unreadable` | only relevant when `dashboard.enabled: true` | for the card layout there is no clock or column to read |
| `render: ffmpeg failed` | see `logs/render_content.txt` | the tail of the log names the filter |

Full background on each of these: `docs/GOTCHAS.md` (70 numbered traps, each
with the measurement that caught it) and `docs/DECISIONS.md` (why the pipeline is
shaped this way).

---

## 5. Rules that must not be broken

1. **One episode at a time.** Finish S1–S11 for a video before downloading the
   next: the analysis and the render both need the GPU and the same 350 GB.
2. **Never re-render an episode that already passed.** Its files are the
   reference for the next one.
3. **Look is shared.** `style.json` at the repo root holds it; an episode may
   override *geometry* only, in `episodes/<EP>/edit/style.json`, never colours
   or fonts.
4. **Descriptions, thumbnails and cards are generated**, never hand-edited.
5. **Every row has an anchor.** No exceptions, no "obviously it is discussed
   there".
6. **Do not touch an episode's `edit/topics.json` after its render** without
   re-running S5–S9: the cuts, the card and the description all derive from it.
