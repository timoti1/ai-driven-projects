# Web interface specification

The top bar carries a Light/Dark color-theme toggle (persisted in `localStorage`, initial
choice follows the OS `prefers-color-scheme`).

The visual language follows the `ai-tutor` site: a light interface, Inter for text,
Manrope for headings, a 264 px sidebar, a 68 px top bar, cards on a soft grey
background, blue accent, restrained shadows and generous spacing. We reuse the
design language, not the code; the two projects remain independent.

No framework and no build step: static HTML, CSS and native ES modules. This keeps
the web client as portable as the rest of the repository and avoids an npm
toolchain for a tool that may run on a benchmark host with no network.

## Design tokens

Taken from `ai-tutor/docs/ux/tokens.json` (light theme).

```css
:root {
  --bg: #f6f7f9;
  --surface: #ffffff;
  --surface-2: #fafafa;
  --surface-3: #f1f3f6;
  --ink: #18181b;
  --text: #3f3f46;
  --muted: #52525b;
  --muted-2: #71717a;
  --border: #e4e4e7;
  --border-strong: #a1a1aa;
  --primary: #2563eb;
  --primary-dark: #1d4ed8;
  --primary-soft: #eff6ff;
  --primary-border: #bfdbfe;
  --success: #15803d;
  --success-soft: #f0fdf4;
  --warning: #b45309;
  --warning-soft: #fffbeb;
  --danger: #b91c1c;
  --danger-soft: #fef2f2;
  --violet: #6d28d9;
  --font: Inter, "Segoe UI", system-ui, sans-serif;
  --display: Manrope, Inter, "Segoe UI", system-ui, sans-serif;
  --mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
  --radius: 12px;
  --radius-lg: 16px;
  --shadow-sm: 0 1px 2px rgba(16, 24, 40, .04);
  --shadow: 0 8px 24px rgba(16, 24, 40, .07);
  --sidebar: 264px;
  --topbar: 68px;
  --max: 1200px;
}
```

Use the system font stack by default. Inter and Manrope are optional local assets,
never fetched from a CDN: the content security policy allows only self-hosted
styles, scripts and fonts. The interface must look correct offline with the fallback
stack.

## Layout

```
+----------------------------------------------------------------------+
| top bar: brand | environment chip | active job | theme | about       |
+----------------+-----------------------------------------------------+
| sidebar        | main content (max 1200px)                           |
|                |                                                     |
|  Run           |  page header: title, description, actions           |
|  History       |                                                     |
|  Compare       |  cards, forms, tables                               |
|  A/B           |                                                     |
|  Load          |                                                     |
|  Targets       |                                                     |
|  Suites        |                                                     |
|  Settings      |                                                     |
|  About         |                                                     |
+----------------+-----------------------------------------------------+
| status bar: version, history roots, active job, connection             |
+----------------------------------------------------------------------+
```

- The sidebar collapses to a drawer below 960 px; a hamburger in the top bar opens
  it.
- The top bar shows a persistent chip when a benchmark is running, with its run id
  and a link to the live view, so navigating away does not hide progress.
- The status bar shows the history root count, the resolved results roots and the
  SSE connection state (`live`, `reconnecting`, `polling`). A lock held by another
  client is shown as `busy: <client> <run id>` with a link to diagnostics.

## Routes

Hash routing, no server rewrite rules required:

| Route | Screen |
|---|---|
| `#/run` | new benchmark |
| `#/history` | run list |
| `#/runs/{root}/{id}` | run detail |
| `#/compare?runs=...` | comparison |
| `#/ab` | A/B and contention |
| `#/load` | background load generator |
| `#/targets` | presets and model discovery |
| `#/suites` | suite definitions |
| `#/settings` | resolved configuration, roots and profiles |
| `#/about` | project description, version, first commit date, capabilities |

Unknown routes render a not-found card with a link to Run.

## Run screen

The most important screen. It is one form in three groups with an advanced panel,
and it must contain every benchmark option.

```
+-----------------------------------------------------------------------+
| Run a benchmark                             [Preview plan] [Run]      |
| Measure prefill, decode, cache and speculative decoding.              |
+-----------------------------------------------------------------------+
| Target                                                                |
|  [preset: local v] [host] [port] [scheme] [path prefix]              |
|  model [ search / select live models v ] [refresh]                    |
|  api key env [PERF_BENCH_KEY]   loaded: Qwen3.8-27B-MTP b4712         |
+-----------------------------------------------------------------------+
| Suites                                                                |
|  [x] health  reachability                                             |
|  [x] prefill prompt processing          [ ] decode generation         |
|  [x] kv-cache prompt cache              [ ] spec-decode drafter       |
|  [x] full    combined                   [ ] custom path [...]         |
+-----------------------------------------------------------------------+
| Run settings                                                          |
|  profile [perf-bench.json v]   tag [baseline]   repeat [3]            |
|  timeout [600]   gpu [auto v]   results directory [results]           |
+-----------------------------------------------------------------------+
| Advanced                                                              |
|  depths [1024] [8192] [32768] [+ add]                                 |
|  prefill sizes [512] [2048] [8192] [+ add]                            |
|  spec-decode prompt tokens [8000]                                     |
|  [ ] use llama-bench binary  exe [........] gguf [........]           |
|  extra args [.......................................]                 |
+-----------------------------------------------------------------------+
```

Form groups use a CSS grid with `repeat(auto-fit, minmax(190px, 1fr))`, so the
number of columns grows with the window instead of leaving unused space. Field
labels are single-line with ellipsis and a title tooltip, and inputs align to the
bottom of their grid cell. Advanced labels are shortened (`Context depths`,
`Prefill sizes`, `Extra args`) to avoid multi-line labels.

Behavior:

- The target row uses a preset selector plus host, port, scheme and path prefix.
  The free-form `targets` field is intentionally not shown; the preset and connection
  fields cover the same use case.
- The model control is a visible select with a chevron, populated from
  `GET /api/models` when the target changes and when **refresh** is pressed. It shows
  a spinner, then either models or an inline explanation (`target unreachable: ...`).
  A model id from the config remains a selectable option.
- Selecting a preset fills host, port, scheme, path prefix, model and key variable.
  Editing any of those fields switches the selector to **Custom**.
- Suite chips show each suite's `description` on hover and below the chip when
  selected. `full` and its component suites can be selected together; duplicate
  cases are the user's responsibility, exactly as in the CLI.
- The profile selector lists whitelisted configuration files. Changing it reloads
  the defaults and the run form is marked as modified; the initial profile is the
  server startup config.
- When the target is remote, the GPU mode shows `auto (server host)` with an inline
  note: GPU counters are collected on the machine running the web server, not on the
  target. The UI suggests `off` unless the server runs on the target.
- `Preview plan` calls `POST /api/plan` and opens a side sheet with the resolved
  targets, suite names, parameters, output path and warnings. This is the visual
  equivalent of `--dry-run`.
- **Add to Queue** appends the current form settings to the server-side run queue
  (`POST /api/queue/add`). The **Run queue** card lists every item with its target,
  tests and tag, a state badge (`queued`, `running`, `done · decode … · prefill …`,
  `failed · error`) and a remove button; **Clear queue** empties it. The queue lives
  in `.run-queue.json` on the server and is loaded for every page open, so a refresh
  or server restart never loses queued benchmarks.
- `Run` starts queued items one after another when the queue is not empty (the
  button shows `Run queue (N)`); while a job is already running the queue is armed
  and starts on the next free moment. With an empty queue `Run` posts the form to
  `/api/runs` as before.
- A 3 s poll of `GET /api/active` keeps the top-bar job chip current, disables
  launch controls marked `data-needs-idle` while busy and re-attaches the live panel
  when the worker moves on to the next queued item. An open tab across a server
  restart refreshes its request token from `/api/session` and retries once.
- The form state is kept in `sessionStorage` while the tab is open. Values are
  written to `localStorage` only after a successful submission, never API keys.
- A literal API key field is hidden behind "use a literal key instead" and displays
  a warning that environment variables are preferred.

### Running state

```
+-----------------------------------------------------------------------+
| Running 20261129-131545   [Cancel]                                    |
| target http://127.0.0.1:8080   model Qwen3.8-27B-MTP                  |
+-----------------------------------------------------------------------+
| progress: suites 0/1  cases 4/12  rows 5      elapsed 02:14           |
| [############-----------------------------]                           |
+-----------------------------------------------------------------------+
| live log                                              [autoscroll]    |
|  target http://127.0.0.1:8080 model=Qwen3.8-27B-MTP                   |
|  health/ping  d=0  health_ok=1  code=200 ...                          |
+-----------------------------------------------------------------------+
| rows table (latest 50)                                                |
|  model | phase | depth | metric | value | started | finished | src     |
+-----------------------------------------------------------------------+
```

- The log pane is an SSE consumer with a bounded DOM (keep the last 500 lines).
- The live rows table shows the model column (and has no Test column); it keeps
  accumulating rows across a queue batch so both models stay visible with their
  own model name.
- A **Performance charts** card under the rows offers three SVG views:
  **Timeline (per condition)**, **Cumulative average** and **Bars**. Line charts
  are split into two separate panels with one y axis each: throughput (decode and
  prefill tok/s) and first-token latency (seconds). Their x axis is the numeric
  context/prompt depth whenever several depths were measured, so the speed drop
  as context fills is directly visible; series are split by model and test/phase
  scenario. Single-run legend labels stay short (test/phase, not the full model
  path); multi-model queues colour by model and use solid/dashed lines for
  decode/prefill. Charts use the same hand-rolled SVG/CSS language as the
  quality-bench dashboard and redraw on every row event.
- The rows table appends as `row` events arrive, newest last, auto-scroll toggle.
- `Cancel` calls the cancel endpoint, shows `cancelling...`, and moves to
  `cancelled` when the stream ends.
- On completion the page shows a result card: run id, headline metrics
  (`prefill_tps`, `decode_tps`, `mtp_acc`, `health_ok`), max spread warning, GPU
  delta, artifact paths and buttons **Open detail**, **Compare**, **Run again**.

### Failure state

A failed job shows the error code and message, the last 50 log lines, and a
**Retry** button that repopulates the form from the failed plan. A partial run is
not silently presented as complete.

## Shared table component

History, Compare, run-detail metrics/raw rows and Targets use one `DataTable`
component in `js/table.js`:

- The table fills the available content width. A per-page minimum width keeps
  columns readable; below it the wrapper scrolls horizontally instead of crushing
  the table. The main content area no longer has a fixed 1200 px cap.
- Every header has a filter icon. The popover offers a text box that narrows the
  value list and checkboxes to select exact values. Filters combine with AND and
  apply across all pages.
- A footer shows `from–to of total`, a page-size selector (`10, 20, 30, 50, 100`,
  default `30`), first/previous/page-number/next/last controls.
- The toolbar shows the row count, **Clear filters** and a **Columns** picker.
  Hidden columns are removed from header and body; the selection is persisted.
- By default every column auto-fits its single-line content: an off-screen copy is
  measured and the widths are applied (headers and cells stay on one line, sort and
  filter icons stay inline with the label). Cells opt into wrapping with
  `cellClass: 'dt-wrap'` and are capped at 360 px; the table scrolls horizontally
  when the columns exceed the content width. Saved manual widths win over auto-fit.
- Headers can be dragged sideways to reorder columns; the order persists per table.
- Clicking a header sorts ascending, again descending. Column widths are resized by
  dragging the right edge or with keyboard arrows.
- Columns, widths, sort, order and page size persist in `ui-settings.json`
  (`POST /api/ui-settings`), with local storage as a fallback.

## History screen

```
+-----------------------------------------------------------------------+
| History                                          [Compare selected]   |
| [search........] [tag v] [model v] [status v] [last 50 v]             |
+-----------------------------------------------------------------------+
| run id        | ts       | tag      | model  | decode | prefill |     |
| 20261129-...  | 13:15    | baseline | Qwen.. | 66.3   | 870.7   |     |
| ...                                                                   |
+-----------------------------------------------------------------------+
```

Columns: selection, run, root, when, tag, model, status (including `historical`,
`partial`, `cancelled`), decode, prefill and MTP acceptance. The table is read-only.

- Nested experiment directories are first-class roots.
- Malformed or truncated run files appear in a warnings panel with the path and
  reason; they are not silently dropped.
- **Columns** and the per-column filter icons come from the shared table component.
- The WHEN column is fixed-width and never wraps.
- Legacy records display the status `historical`; the API keeps `legacy` for
  compatibility.
- The global search and status controls narrow the server result before the table
  filters and paginates it.
- Pagination is client-side over up to 500 loaded runs, with 30 rows per page by
  default.
- Empty state: "No runs yet. Start a benchmark." with a link to Run.

## Run detail screen

```
+----------------------------------------------------------------------+
| 20261129-131545  baseline                     [Compare] [Export]     |
| target ...  model ...  engine ...  started ...  duration ...         |
+----------------------------------------------------------------------+
| [prefill 870.7] [decode 66.3] [mtp_acc 0.586] [health ok]            |
+----------------------------------------------------------------------+
| Metrics                                                              |
| test | phase | depth | metric | median | min | max | spread | n      |
| ...                                                                  |
+----------------------------------------------------------------------+
| Charts                                                               |
|  prefill tok/s vs prompt tokens      decode tok/s vs depth           |
+----------------------------------------------------------------------+
| GPU       | raw rows (collapsible, paginated)                        |
+----------------------------------------------------------------------+
```

- Headline cards show the best value per metric and the number of rows.
- The pivot uses the same rows and the same spread rule as `summarize.py`: median,
  min, max, `spread_pct`, warning badge above 10% with at least two values.
- Charts are a later increment; the first implementation shows the pivot table
  and raw rows. When added, they will be inline SVG generated in the frontend with
  no chart library: depth or prompt size on X, metric on Y, one line per phase or
  variant, missing points as gaps.
- Metrics and raw rows are shared `DataTable` instances with column filters,
  visibility, resizing and pagination. The detail view shows the first 50 raw rows.
- Unusually long `detail` values wrap inside their cell and keep the full value as a
  tooltip.
- Unknown metrics are rendered generically from the `metric` field; the UI does not
  need a code change for a new case type.
- Warnings such as `cache_bust=False`, spread above 10% or `partial` status are
  shown next to the headline cards and in the metrics table.
- Export offers CSV and JSON downloads and shows the server-side artifact paths.

## Settings screen

Shows the resolved configuration file path, its values, the effective form defaults,
history roots, profiles and the UI preferences file. **Reset table layout** clears
all saved column visibility, widths and sort choices. Editing configuration remains
a filesystem operation.

## About screen

Explains what the harness measures, which engines it supports, the three clients,
the version and the first commit date. Configuration moved to Settings.

## Compare screen

- Uses the shared table component over the `summarize.py` pivot.
- Header labels use `tag · model-basename`, not the full GGUF path. The full label
  remains available as a tooltip.
- `test`, `phase`, `depth`, `metric` and every run column can be filtered, hidden,
  resized and sorted by clicking the header.
- `test` and `phase` are redundant for some workflows and can be hidden; the choice
  persists.
- Pagination follows the shared footer: `10, 20, 30, 50, 100`, default `30`.
- `mtp_acc` is presented as a ratio in its own column, never merged into a tok/s
  chart or sorted together with throughput.
- A **Save markdown** button posts to `/api/summary` and shows the written path.

## A/B screen

- Spec selector from `GET /api/ab/specs` (no free-form shell input).
- Mode toggle **ab** / **probe**; fields for reps, rounds, gen, prompt tokens, port,
  ready timeout, timeout, out, tag.
- A warning card explains that the selected spec launches processes on the host.
- Running view reuses the job log and row table.
- Result view shows the aggregate table from `ab.py`: per-arm prefill, decode,
  spread, `mtp_acc`, `draft_per_out`, rounds ok, and the delta against the
  reference arm. Probe results show idle, busy, delta and the verdict.

## Load generator screen

Fields from `hammer.py`: target, model (live list), prompt, max tokens, concurrency,
duration, timeout, temperature. The running card shows `ok`, `errors`, elapsed and
the effective URL. **Stop** sets the job's stop event. No result files are written.

## Targets and suites screens

- **Targets** lists `presets/targets.json` entries with host, port, scheme, path
  prefix, model and key variable name. Each has **Use** (fills the run form) and
  **Check models** (calls `GET /api/models` and shows the live list).
- **Suites** lists `tests/*.json` with description and cases. Each case shows its
  type, sweep values, tokens and other keys. **Use** selects the suite on the run
  form.
- Editing is not part of the first delivery. The UI explains that files are the
  source of truth and shows their paths.

## Persisted table preferences

The browser sends `{ "tables": { "history": { "columns": [...], "widths": {...},
"sort": "depth", "order": "desc" }, "compare": { ... } } }` to
`POST /api/ui-settings`. The server writes
`ui-settings.json` (by default under the user config directory, override with
`--ui-settings`) and returns the normalized document. The UI keeps a local-storage
copy as a fallback, so a briefly unavailable server does not reset the layout. Table
preferences are intentionally user-scoped, not part of the run history.

## Component inventory

| Component | Used for |
|---|---|
| `card` | page sections, result blocks, empty and error states |
| `page-header` | title, subtitle, primary and secondary actions |
| `field`, `field-row` | labelled inputs with help and error text |
| `select`, `combo` | presets, models, page size |
| `chip`, `chip-group` | targets, suites, depths, run selection |
| `segmented` | scheme, GPU mode, A/B mode |
| `advanced-panel` | disclosure for less common options |
| `DataTable` | shared table with filters, pagination, column picker and resizing |
| `badge` | status, spread warning, best value, engine |
| `progress` | job progress bar |
| `log-pane` | live SSE log with autoscroll |
| `side-sheet` | plan preview, run summary |
| `modal` | confirmation for cancel and for running a shell-template spec |
| `toast` | short success and error messages |
| `skeleton` | loading placeholders |
| `empty-state` | first-run guidance |

All interactive components have visible focus, an accessible name and a keyboard
path. Tables use `<table>` with `<th scope>`, not div grids.

## State and data flow

```
app.js --fetch/SSE--> server --SSE events--> app.js --render--> DOM
   |
   +-- sessionStorage (form draft)
   +-- localStorage (last successful form values, no secrets)
```

- `app.js` holds a small `state` object: `options`, `config`, `targets`, `suites`,
  `job`, `history`, `compare`. The first implementation keeps views in the same
  module; splitting them is a later refactor.
- Pure formatting and pivot helpers are ordinary functions, unit-testable without a
  DOM once they are extracted.
- SSE reconnection uses exponential backoff capped at 10 seconds; after three
  failures the UI switches to polling and shows `polling` in the status bar.
- All server strings are inserted with `textContent`, not `innerHTML`, except for
  the markdown preview, which is rendered as plain text in a `<pre>`.

## Accessibility and responsiveness

- Target WCAG AA contrast; the token palette above already meets it for body text.
- Every form control has a `<label>`; errors are linked with `aria-describedby`.
- Toasts use `role="status"`; the log pane uses `aria-live="polite"` but is not
  announced on every line (batch announcements every second).
- Respect `prefers-reduced-motion`; transitions are 120–200 ms.
- Respect `forced-colors` and `prefers-contrast`; focus outlines remain visible when
  the operating system overrides colors.
- Modals trap focus, close on `Escape`, restore focus to the opener and have an
  accessible title.
- Data tables have a `<caption>`, `<th scope>` and a text alternative for sparkline
  charts.
- Breakpoints: 1280 px full layout, 960 px collapsed sidebar, 720 px single-column
  form, tables become horizontally scrollable with sticky first column.
- Print stylesheet for the run detail and comparison tables.

## Browser support

- Current Chromium, Firefox and Safari, plus the browser shipped with Windows 10/11.
- Native ES modules, `fetch`, `EventSource`, `AbortController` and CSS custom
  properties are required; no transpilation and no polyfill bundle.
- The page is served over `http://127.0.0.1` and must work with no internet access.
- A missing `EventSource` falls back to polling; a missing `AbortController` disables
  cancel-in-flight requests but not job cancellation.

## Frontend files

```
static/
├── index.html
├── styles.css
└── js/
    ├── app.js          # router, API client, views
    └── format.js       # pure short-label and date helpers
```

The first implementation keeps the views in `app.js`; pure display helpers live in
`format.js`. Splitting the API client, state and views further is a later refactor.

Localization: the interface is English, matching the repository and the CLI. Strings
are currently inline in `app.js`; extracting them into `strings.js` is a later
refactor.
