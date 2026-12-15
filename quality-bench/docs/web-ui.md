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

Unknown routes render a not-found card. The top bar keeps an `active job` chip and
the SSE connection state (`live`, `reconnecting`, `idle`); the status bar shows the
version, the runs root and the last message.

## Run screen

One form in three groups plus an advanced panel, mirroring `run.sh`:

- **Endpoint** — host, port, scheme, path prefix; a model select filled from
  `/v1/models` (plus a free-text "Other model id…" option), API key env var,
  provider and pi `api` overrides, and a Refresh models button. When the server
  reports a `context_length`, the Context field is pre-filled.
- **Benches** — one chip per bench with its short label and question count; none
  unchecked by default.
- **Run settings** — run id, seed, temperature, retries, context window, RESUME.
- **Advanced** — SSH target for the GGUF lookup and the skip-lookup flag.

`Preview` shows the resolved command, run name and public environment without
starting anything. `Run` starts the job and replaces the page bottom with the live
panel: two progress rows, elapsed time, the streaming log, a link to the run detail
and a Score button that appears as soon as the run finishes.

The two bars answer two different questions:

- **Overall** — questions answered across the whole run (`123 / 1230 questions (10%)`).
  The total is the sum of the selected benches' question counts (200 MMLU, 100 GSM8K,
  200 ARC, 200 HellaSwag, 100 MATH, 200 WinoGrande, 100 BBH, 30 HumanEval, 50
  Terminal, 50 Terminal-hard = 1230 for a full run, less for a subset). It is read
  from the run directory, so it moves inside a bench, not only between benches.
- **Current bench** — progress within the bench whose container is running
  (`MMLU — 12 / 200 questions`), and the bench line above the log keeps
  `bench 3/10: ARC-Challenge`.

Both bars stay at their real values when the job ends, so a cancelled or failed run
shows how far it got.

Progress never depends on the in-memory job: the page polls
`GET /api/runs/<RUN>/progress` every 2.5 s while a run is live, so the bars also work
for a run started from the CLI and for a browser refresh after `web.py` was
restarted. With no tracked job, `reattachJob` falls back to `GET /api/active` and
attaches to the `run.sh` process found on the host (Cancel is hidden, Score appears
when the process ends).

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

Notes shown under the chart: the curve covers the 1200 answerable questions and leaves
HumanEval out (its per-question result would require running the code) — HumanEval still
appears in the bar charts. Partial runs simply end earlier on the curve and use their
answered subset for bars. Colours: 8-colour palette (`#2563eb, #dc2626, #059669,
#d97706, #7c3aed, #0891b2, #db2777, #65a30d`) assigned in selection order.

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