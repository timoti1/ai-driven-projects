# Web UI

Same visual language as `perf-bench` and `ai-tutor`: light interface, Inter for text,
Manrope for headings, a fixed sidebar, cards on soft grey, blue accent, restrained
shadows. `styles.css` and `js/table.js` are the perf-bench files; no framework and
no build step (static HTML, CSS and native ES modules).

## Design tokens

`--bg #f6f7f9`, `--surface #fff`, `--surface-2 #fafafa`, `--surface-3 #f1f3f6`,
`--ink #18181b`, `--text #3f3f46`, `--muted #52525b`, `--border #e4e4e7`,
`--primary #2563eb`, `--primary-dark #1d4ed8`, `--primary-soft #eff6ff`,
`--success #15803d`, `--warning #b45309`, `--danger #b91c1c`,
`--radius 12px`, `--shadow 0 8px 24px rgba(16,24,40,.07)`, `--sidebar 240px`,
`--topbar 64px`. Below 960 px the sidebar becomes a horizontal nav and grids
collapse to one column.

## Routes

| Route | Screen |
|---|---|
| `#/run` | run form, resolved plan, live job log |
| `#/history` | run table with filters and column picker |
| `#/runs/<RUN>` | run detail: metrics, per-bench table, questions, raw answers, artifacts |
| `#/compare` | comparison table (all scored runs, or `?runs=A,B` selected in History) |
| `#/report` | summary table plus per-run correct/total breakdown |
| `#/tools` | verify, clean (archive/purge), restore from archive, prepare scripts |
| `#/settings` | config editor, llama-swap model keys, model aliases |
| `#/about` | counts, CLI/web parity table, where the artifacts live |

On the run detail page an incomplete run (status `partial`/`raw`, not executing)
gets a **Resume** button next to Verify/Score that does the same jump to the Run
page (while the run is executing it reads *Running…*).

**Busy state on buttons.** Only one job or run can execute at a time, so every control
that starts one — Score, Verify, Resume, Clean, Prepare, the live panel's Score/Resume
and the History row Resume — is marked `data-needs-idle` and disabled (with a tooltip
explaining why) whenever `GET /api/active` reports `busy` (a `run.sh` process or a job
is running). The page polls that endpoint every 3 s, on every route change and right
after a job ends, so the buttons re-enable by themselves once the run finishes; no red
error toast appears from clicking something impossible.

The top bar has a Light/Dark color-theme toggle (saved in `localStorage`, initial choice follows the OS `prefers-color-scheme`); dark mode uses the same palette as the llama-metrics dashboard.

Unknown routes render a not-found card. The top bar keeps an `active job` chip and
the SSE connection state (`live`, `reconnecting`, `idle`); the status bar shows the
version, the runs root and the last message.

## Run screen

One form in three groups plus an advanced panel, mirroring `run.sh`:

- **Endpoint** — host, port, scheme, path prefix; a model select filled from
  `/v1/models` (plus a free-text "Other model id…" option), API key env var,
  provider and pi `api` overrides, and a Refresh models button. The list is fetched
  silently when the page opens (memoised for a minute per endpoint): if the
  inference server is busy with a benchmark and the probe times out, nothing pops
  up — only the explicit **Refresh models** button shows a `models: …` error toast.
  A tab left open across a `web.py` restart no longer fails on its stale request
  token: the client re-reads it from `/api/session` and retries the call once. When the server
  reports a `context_length`, the Context field is pre-filled.
- **Benches** — one chip per bench with its short label and question count; none
  unchecked by default.
- **Run settings** — run id, seed, temperature, retries, context window, RESUME.
- **Advanced** — SSH target for the GGUF lookup and the skip-lookup flag.

**Run queue.** Next to **Run** there is **Add to Queue**: it stores the current form
(model, run id, note, seed, benches, endpoint, …) as an item of the **server-side
queue** (`POST /api/queue/add`, persisted in `quality-bench/.run-queue.json`). The *Run
queue* card below the form is rendered from `GET /api/queue` (polled with the 3 s busy
tick and refreshed on every queue step), so the queue survives a page refresh, a
navigation and a `web.py` restart. Queued rows have ▲/▼ buttons to move a model
earlier or later (`POST /api/queue/reorder`), including while a queue batch is
running. Each row shows the model/settings, a state badge
(`queued`, `running`, `done · 94.1%`, `failed · exit code 2`) and a ✕ for anything not
currently running; *Clear queue* empties it. Entries left in the old browser-local key
`qb.run.queue` by earlier builds are migrated into the server queue on first load and
the local key is removed. The primary Run button is a toggle: `Run queue (N)` /
`Resume queue (N)` when idle, and `Cancel queue` / `Cancel run` while work is
active; cancelling disarms the queue and keeps remaining items queued.

**Run** with queued items calls `POST /api/queue/start`: the queue is armed and, when
idle, all queued items start as **one continuous job** — the steps run one after another
(same SSE stream, progress bars and log restart for the next model), and after every
run that finishes successfully `score.py <run>` is executed automatically so the queued
models are fully evaluated without anyone at the keyboard. If another job or a CLI run
is busy, `start` only arms the queue (`started: false`); a server worker checks every
2 s and starts the batch as soon as the bench is free — so entries added **while a run
is going** (or left armed over a restart) are picked up automatically and the Run page
re-attaches to the new job. The live panel keeps `queue i/N · done: … · next: …`, and
the Live Dashboard history of the queue's runs lives in `qb.live.dashRuns`.

`Preview` shows the resolved command, run name and public environment without
starting anything. `Run` starts the job and replaces the page bottom with the live
panel: two progress rows, elapsed time, the streaming log, a link to the run detail
and a Score button. Web-started runs are auto-scored as soon as run.sh finishes (the
same for single runs and queue batches), so the live dashboard gets the official score
without pressing Score; the button remains for a manual re-score.

The two bars answer two different questions:

- **Overall** — questions answered across the whole run (`123 / 1420 questions (9%)`).
  The total is the sum of the selected benches' question counts (100 MMLU, 100 GSM8K,
  100 ARC, 100 HellaSwag, 100 MATH, 100 WinoGrande, 100 BBH, 100 MMLU-Pro,
  100 SuperGPQA, 100 GPQA, 100 AIME, 30 HumanEval, 50 Terminal, 50 Terminal-hard,
  86 ClassEval, 104 Polyglot = 1420 for a full run, less for a subset). It is read
  from the run directory, so it moves inside a bench, not only between benches.
- **Current bench** — progress within the bench whose container is running
  (`MMLU — 12 / 100 questions`), and the bench line above the log keeps
  `bench 3/16: ARC-Challenge`.

Both bars stay at their real values when the job ends, so a cancelled or failed run
shows how far it got.

Progress never depends on the in-memory job: the page polls
`GET /api/runs/<RUN>/progress` every 2.5 s while a run is live, so the bars also work
for a run started from the CLI and for a browser refresh after `web.py` was
restarted. With no tracked job, `reattachJob` falls back to `GET /api/active` and
attaches to the `run.sh` process found on the host (Cancel is hidden; Score stays
available for a manual re-score). This runs on **every route change**, not only on a full page
load: leaving the Run page clears SSE and the timers (`detachLive`), coming back
re-attaches to the running job or `run.sh` process automatically — no manual Refresh.
When nothing is executing, no live panel is shown.

The log pane has the same two sources: a tracked job streams lines over SSE, while an
attached run polls `GET /api/runs/<RUN>/log` (the `run.log` written by `run.sh`, or the
rendered `pi_stream_<bench>.jsonl` for older runs), so the pane is never empty after a
reload. If no run is executing, the Run page shows the newest partial run from the last
two hours in the same panel with its final numbers, final log and a **Resume run**
button (starts `run.sh` again with `RESUME=1` and the same model / run id / seed /
benches); the run detail page also has the saved log under *Run log*.

## Dashboard (charts)

A `Dashboard` card sits on the run detail page (just above the benchmark table) and on
the Compare page. It is a configurable chart over the same data the tables show, drawn
as hand-rolled SVG in `js/charts.js` — no chart library, no network, works offline.

Controls: a **Chart** selector with three kinds and a chip row to pick which runs to
compare. The page's own run is always selected first and keeps the first palette colour
(`#2563eb`), so it is the fixed reference; up to two more runs are pre-selected and any
run with a score or some answers can be added. Legend entries carry the colour, the
config label and the run name; `Only current run` resets the selection.

| Chart | What it shows | Hover |
|---|---|---|
| `Benchmark bars` | grouped bars: one group per benchmark (MMLU … TermH), one bar per selected run | bar tooltip: benchmark — run: acc% (correct/total) |
| `Overall score bars` | one bar per selected run, its overall accuracy, status as a sub-label | tooltip with status |
| `Cumulative accuracy` | a line per run: accuracy % after every answered question, in sample order; dashed vertical lines mark the benchmark boundaries; x axis = questions answered | guide line + tooltip listing every series at the nearest answered count (`acc%`, correct/answered) |

**Live Dashboard** (button next to *Score this run* in the live panel) opens the same
cumulative-accuracy chart in the live panel. For a single run it shows one curve; for a
queue it draws **one coloured curve per model** — finished runs keep their colour, the
running one grows from left to right, and the legend names each run. The curves are
recomputed from the recorded answers on every 2.5 s progress poll (the same `/curve`
data, cached server-side on the answers' mtime), so the final picture is the whole
queue's result. The list of queue runs is remembered in `localStorage`
(`qb.live.dashRuns`) across navigation, reloads and job boundaries; an explicit new
start (Run / Resume) resets it. Whether it is open is
remembered per run in `localStorage` (`qb.live.dashboard`), so leaving the Run page,
coming back or reloading the page restores it automatically; closing it is remembered
too.

Notes shown under the chart: the curve covers the 1200 answerable questions and leaves
HumanEval out (its per-question result would require running the code) — HumanEval still
appears in the bar charts. Partial runs simply end earlier on the curve and use their
answered subset for bars. Colours: 8-colour palette (`#2563eb, #dc2626, #059669,
#d97706, #7c3aed, #0891b2, #db2777, #65a30d`) assigned in selection order.

## Reload notice

Hash routing does not reload the document, so after `web.py`'s static files change an
open tab would keep the old JS/CSS. `index.html` carries a fingerprint of the static
files (`meta[name=qb-assets]`, injected from their mtime/size) and the 3 s busy poll
compares it with `GET /api/health` → `assets`; on mismatch a **UI updated — reload**
button appears in the top bar and reloads the page.

## CLI output modal

**compare.py output** / **report.py output** open a modal that can be **resized** by
dragging its bottom-right corner (CSS `resize: both`, default ~1100 px × 70 vh). The
text inside is rendered as fixed-width output (`white-space: pre`) and scrolls
horizontally instead of wrapping, so the column layout of the CLI tables stays intact:
widen the modal to see more columns.

## Tables

Every list uses the shared `DataTable` (perf-bench `js/table.js`): sortable headers,
per-column value filters, column visibility, drag-resized columns, page size and
pagination. Preferences (columns, widths, column order, sort, page size, last run
form) are stored in localStorage and mirrored to `POST /api/ui-settings`, so they
follow the user across every table of the app.

**Column order** is free: grab any header cell (the cursor turns into a grab hand)
and drag it left or right — a blue line marks the insertion side before you drop, and
dropping moves that column to the new place for every row (cells, widths and the
Columns menu follow). The chosen order is saved per table as `columnOrder` and
re-applied on reload; columns the table defines later are appended after the saved ones.

Status rendering: `complete` (green), `partial` (amber), `raw` (grey), plus a
`scored` badge. Accuracy, time and context cells are right-aligned monospace with
tabular numerals; long notes wrap.

The first (always visible) column carries a **Resume** button for every incomplete run
— it starts `RESUME=1` and takes you to the Run page, where the run shows its live
components; a run that is executing right now offers **Live** instead (jump to the Run
page). Complete runs have no button. The History page itself never renders the live
progress/log/dashboard components: only the main Run page does, while the top-bar chip
on other pages merely names the running job.

History also surfaces the model's launch parameters, collected automatically at run
start from the llama-swap config (`meta_<RUN>.json` → `params`):

| Column | Value |
|---|---|
| `Ctx` | context window (from `--ctx-size` / `--max-context`, falling back to the recorded `context_size`) |
| `KV` | KV cache quantisation (`-ctk`/`-ctv`, e.g. `q4_0/q4_0`, `q8_0/q4_0`; Strata: `--kv int8`) |
| `Draft KV` | drafter cache quantisation (`-ctkd`/`-ctvd`) |
| `Spec / MTP` | speculative decoding summary: spec type and draft count, e.g. `draft-dflash ×5`, `draft-mtp ×3`, `mtp ×4`; tooltip shows the draft model |
| `Reasoning` | `effort / budget N`, e.g. `low / budget 4096`, plus `no preserve` when `--no-reasoning-preserve` |
| `Engine` | executable basename (`llama-server`, `strata`) |

Columns are in the Columns picker; the default history view shows Ctx, KV, Spec/MTP
and Reasoning. The run detail page repeats KV / Spec / Reasoning as metric tiles and
has a **Model parameters** card listing every parsed value (engine, sampling, batch,
parallel, flash-attn, device, expert cache, KV resident, …).

## Tools screen

- **Verify** — run picker plus the button; output streams into the job log.
- **Resume** — next to Verify: continues the selected run with `RESUME=1` (same
  model, run id, seed and bench subset from `run_meta.json`) and jumps to the Run
  page, where the resumed run appears in the live panel. Refuses complete runs and
  runs that are already executing.
- **Clean** — one chip per run, Select all, Archive selected (moves to `.prev_runs/`)
  and Purge selected (deletes); the log lists what was moved or deleted.
- **Archived runs** — table with a Restore button per row, restoring the run, its
  results and its meta.
- **Prepare** — the four sample-building scripts.

## Accessibility and offline behaviour

Skip link, `aria-current` on the active nav item, `aria-sort` on sorted headers,
`aria-live` on the job log and the toast, focus moved to `main` on every route
change, keyboard resizing of columns, and `prefers-reduced-motion` respected. Fonts
fall back to the system stack; nothing is fetched from a CDN.
The live cumulative chart also grows while ClassEval/Polyglot tasks finish: those
`.done` tasks add progress points with the last graded accuracy (shown as `pending
grading` in the chart note) instead of leaving the graph frozen.
