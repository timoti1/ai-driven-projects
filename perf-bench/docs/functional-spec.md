# Functional specification and client parity

The rule for this project: **the three clients are the same tool with different
surfaces**. Any capability of the command line is available in the terminal UI and
in the web UI. Any default of the command line is the default of the web UI. The
only difference is where the output is rendered.

## Canonical defaults

These values move into `perfbench/options.py` and are used by every client. They
are the current effective defaults of `bench.py`; no value changes during the
refactor.

| Option | Default | Notes |
|---|---|---|
| `host` | `127.0.0.1` | applied to a target that does not define its own |
| `port` | `8080` | same |
| `scheme` | `http` | `http` or `https` |
| `path_prefix` | empty | inserted before `/v1/...`, e.g. `/api` |
| `target` | empty | preset name or `host:port`; repeatable |
| `model` | empty | required unless the plan is a dry run or a listing |
| `api_key_env` | empty | name of the environment variable holding the key |
| `api_key` | empty | literal key, less secure, never persisted or returned |
| `tests` | `full` | comma list of built-in names or a suite file path |
| `tag` | empty | grouping label |
| `depths` | `1024,8192,32768` | decode context depths |
| `pp_sizes` | `512,2048,8192` | prefill sizes |
| `prompt_tokens` | `8000` | prompt size for `spec-decode` |
| `out` | `<repo>/results` | results directory |
| `gpu` | `auto` | `auto` or `off` |
| `repeat` | `3` | repetitions per measurement |
| `timeout` | `600` | seconds per request |
| `llama_bench` | empty | path to the `llama-bench` executable |
| `gguf` | empty | model file for `llama-bench` |
| `bench_args` | empty | extra arguments passed verbatim |
| `dry_run` | false | build and show the plan, do not execute |

Defaults for the other entry points:

| Entry point | Defaults |
|---|---|
| `ab.py` | `reps=3`, `rounds=2`, `gen=1024`, `prompt_tokens=8000`, `port` from spec or `8080`, `ready_timeout` from spec or `420`, `timeout=1800`, `out=results`, `tag=<mode>` |
| `hammer.py` | `host=127.0.0.1`, `port=8080`, `path_prefix=""`, `max_tokens=512`, `concurrency=2`, `duration=120`, `timeout=900`, `temperature=0.7`, fixed default prompt |
| `summarize.py` | `csv=results/runs.csv`, `group_by=tag,model`, all metrics, no `last` limit, `out=<csv dir>/summary.md` |

Two representation details are preserved deliberately:

- `--dry-run` currently prints `"out": "results"` while a real run resolves it to
  `<repo>/results`. The plan object carries the resolved path; the legacy dry-run
  renderer keeps the relative string for compatibility, and the parity test compares
  `out_resolved` rather than the display string.
- Lists may arrive as comma strings from flags or as arrays from a config file. The
  core accepts both and normalizes before validation.

Configuration profiles extend the single `--config` file for the web client: the
server discovers whitelisted profiles from the repository root and `--profile-dir`,
and a run request may name one. The CLI keeps its unrestricted `--config` path. The
profile selection is an additive capability, not a change to the resolution order.

## Resolution order

Unchanged from the current CLI:

```
CLI flags > config file > built-in defaults
```

Config search order:

1. `--config <path>`;
2. `$PERF_BENCH_CONFIG`;
3. `./perf-bench.json`, `./perf-bench.yaml`, `./.perf-bench.json`;
4. `%APPDATA%\perf-bench\config.json` on Windows;
5. `$XDG_CONFIG_HOME/perf-bench/config.json|yaml`, or
   `~/.config/perf-bench/config.json|yaml`.

Presets: `--config` file `presets` key, then `presets/targets.json`, then
`presets/targets.example.json`.

If a config file has no `targets` or `target` block but does have top-level
`host`/`port`/`model`, those fields become the target. This lets a simple
`perf-bench.json` drive the web form defaults without a presets file.

`--target local` resolves the preset. `--target host:port` parses the last colon as
the port. A target may also be a structured object from the config file, including
its own `api_key_env`, `path_prefix`, `scheme` and `model`; the web request accepts
both strings and objects. `--host/--port/--model/...` also create a target. If no
target is resolved, the CLI prints usage and exits `2`; the web API returns `400`
with the same explanation. This behavior is a test fixture.

## Capability matrix

Every row must be present in every client. The API field column is the JSON field
name used by `POST /api/runs` and `POST /api/plan`.

### Benchmark options (`bench.py`)

| Capability | CLI | TUI | Web UI | API field | Default |
|---|---|---|---|---|---|
| Choose config file | `--config` | startup flag / settings | server startup or whitelisted profile | `config` or `profile` | auto-discovered |
| List config profiles | not applicable | Settings screen | profile dropdown | `GET /api/profiles` | discovered |
| Choose target preset or `host:port` | `--target` (repeatable) | multi-select + host fields | preset + host/port fields; free-form targets hidden | `targets: []`, `host`, `port` | empty |
| Structured target object | config file | target editor | target editor | `targets: [{}]` | — |
| Live model list | not applicable | `m` model picker | searchable combo box with refresh | `GET /api/models` | — |
| Host | `--host` | field | field | `host` | `127.0.0.1` |
| Port | `--port` | field | field | `port` | `8080` |
| Scheme | `--scheme` | toggle | segmented control | `scheme` | `http` |
| Model id | `--model` | combo box with live models | searchable combo box with live models | `model` | empty |
| API key environment variable | `--api-key-env` | field | field | `api_key_env` | empty |
| Literal API key | `--api-key` | masked field | masked field with warning | `api_key` | empty |
| URL path prefix | `--path-prefix` | field | field | `path_prefix` | empty |
| Suites | `--tests` | multi-select chips + custom path | multi-select chips + custom path | `tests: []` | `["full"]` |
| Tag | `--tag` | field | field | `tag` | empty |
| Context depths | `--depths` | token editor | token editor (add/remove) | `depths: []` | `[1024, 8192, 32768]` |
| Prefill sizes | `--pp-sizes` | token editor | token editor | `pp_sizes: []` | `[512, 2048, 8192]` |
| Spec-decode prompt tokens | `--prompt-tokens` | number | number | `prompt_tokens` | `8000` |
| Results directory | `--out` | path field | path field under a configured root | `out` | `<repo>/results` |
| History roots | not applicable | Settings screen | root selector on History | `GET /api/roots` | configured roots |
| GPU probe mode | `--gpu` | toggle | segmented control | `gpu` | `auto` |
| Repetitions | `--repeat` | number | number | `repeat` | `3` |
| Request timeout | `--timeout` | number | number | `timeout` | `600` |
| llama-bench executable | `--llama-bench` | path field | path field | `llama_bench` | empty |
| GGUF file | `--gguf` | path field | path field | `gguf` | empty |
| llama-bench extra args | `--bench-args` | text | text | `bench_args` | empty |
| Dry run | `--dry-run` | preview button | "Preview plan" button | `dry_run` | false |
| List suites | `--list-tests` | Suites screen | Suites screen | `GET /api/suites` | — |
| List presets | `--list-targets` | Targets screen | Targets screen | `GET /api/targets` | — |

### Execution modes

| Capability | CLI | TUI | Web UI | API |
|---|---|---|---|---|
| Benchmark suites | `bench.py` | Run screen | Run screen | `POST /api/runs` (`mode=bench`) |
| llama-bench run | `--llama-bench` | Advanced run | Advanced run | `mode=llama-bench` |
| A/B interleaved comparison | `ab.py ab --spec` | A/B screen | A/B screen | `POST /api/ab/plan`, `POST /api/ab/runs` |
| Contention probe | `ab.py probe --spec` | A/B screen | A/B screen | `POST /api/ab/runs` (`mode=probe`) |
| Background load | `hammer.py` | Load screen | Load screen | `POST /api/hammer/runs` |
| Cancel a running job | `Ctrl+C` | `c` / `Esc` | Cancel button | `POST /api/jobs/{id}/cancel` |
| Live progress | stdout | log pane | SSE log pane and row table | `GET /api/jobs/{id}/events` |

### A/B options (`ab.py`)

| Capability | CLI | TUI | Web UI | API field | Default |
|---|---|---|---|---|---|
| Spec file | `--spec` | whitelisted select | whitelisted select | `spec` | required |
| Repetitions | `--reps` | number | number | `reps` | `3` |
| Rounds | `--rounds` | number | number | `rounds` | `2` |
| Generated tokens | `--gen` | number | number | `gen` | `1024` |
| Prompt tokens | `--prompt-tokens` | number | number | `prompt_tokens` | `8000` |
| Port | `--port` | number | number | `port` | spec or `8080` |
| Ready timeout | `--ready-timeout` | number | number | `ready_timeout` | spec or `420` |
| Request timeout | `--timeout` | number | number | `timeout` | `1800` |
| Output directory | `--out` | path | path | `out` | `results` |
| Tag | `--tag` | text | text | `tag` | mode name |

### Load generator options (`hammer.py`)

| Capability | CLI | TUI | Web UI | API field | Default |
|---|---|---|---|---|---|
| Host | `--host` | field | field | `host` | `127.0.0.1` |
| Port | `--port` | field | field | `port` | `8080` |
| Model | `--model` | live combo | live combo | `model` | required |
| Path prefix | `--path-prefix` | field | field | `path_prefix` | empty |
| Prompt | `--prompt` | textarea | textarea | `prompt` | built-in essay prompt |
| Max tokens | `--max-tokens` | number | number | `max_tokens` | `512` |
| Concurrency | `--concurrency` | number | number | `concurrency` | `2` |
| Duration | `--duration` | number | number | `duration` | `120` |
| Timeout | `--timeout` | number | number | `timeout` | `900` |
| Temperature | `--temperature` | number | slider/number | `temperature` | `0.7` |

### History and comparison (`summarize.py` and results)

| Capability | CLI | TUI | Web UI | API |
|---|---|---|---|---|
| List runs | read CSV / files | History screen | History screen | `GET /api/runs` |
| Nested roots | walk directories | root selector | root selector | `root` query |
| Run status | read JSON | badge | badge | `status` |
| Malformed run warning | skip with note | warning row | warning card | `skipped` in health |
| Filter by tag, model, target, date | `--last`, grouping | filters | filters and search | query parameters |
| Run detail | open JSON | Detail screen | Detail screen | `GET /api/runs/{root}/{id}` |
| Metric pivot | `summarize.py` | Compare screen | Compare screen | `GET /api/summary` |
| Group by | `--group-by` | multi-select | multi-select | `group_by` |
| Metric filter | `--metric` | select | select | `metric` |
| Last N runs | `--last` | number | number | `last` |
| Spread warning over 10% | markdown `⚠` | badge | badge | `spread_pct` |
| Best value highlight | markdown bold | highlight | highlight | `best: true` |
| Export CSV | read `runs.csv` | file path shown | Download button | `GET /api/runs/{root}/{id}/export?format=csv` |
| Export JSON | run file | file path shown | Download button | `GET /api/runs/{root}/{id}/export?format=json` |
| Backup a history root | copy files | path shown | Download archive | `GET /api/roots/{root}/export` |
| Write markdown summary | `--out` | save action | Save markdown button | `POST /api/summary` |

## User flows

### Run a benchmark

1. Choose a target: a preset from `presets/targets.json`, a previously used target,
   or a custom `scheme://host:port`.
2. Pick a model. The model list comes from `GET /v1/models` on that target. The free
   text field remains editable, because not every endpoint lists models.
3. Choose suites. Built-in suites show `description` from their JSON; a custom suite
   path can be entered.
4. Optionally open **Advanced** for depths, prefill sizes, prompt tokens, repeat,
   timeout, GPU mode, output directory and tag.
5. Optionally press **Preview plan** and inspect the resolved targets, suites and
   parameters. This is the web equivalent of `--dry-run`.
6. Press **Run**. The job is queued, then starts. The page switches to a running
   state with a live log, a growing results table and a cancel button.
7. On completion, the page shows the saved run id, a metric summary, the paths of
   the JSON and CSV artifacts, and links to the run detail and comparison screens.

Same flow in the TUI, with keyboard navigation and the same fields in the same
groups. Same flow on the command line with flags.

### Browse history

1. Open **History**. Runs are listed newest first with run id, timestamp, tag,
   target, model, suites, status and the headline metrics (`health_ok`,
   `prefill_tps`, `decode_tps`, `mtp_acc`, `cache_hit_tps`).
2. Choose a history root when more than one is configured. Nested experiment
   directories such as `results/fusion-decode-sweep/` are first-class roots, not
   hidden subfolders.
3. Filter by root, tag, model, target, suite, status and free-text search; sort by
   time or by a metric.
4. Open a run to see its metadata, pivot table by phase and depth, spread badges,
   GPU information, raw rows, journal status and export buttons.
5. Select two or more runs and press **Compare** to build the pivot used by
   `summarize.py`, with median values, spread percentages and best-value highlight.
6. **Save markdown** writes the same `summary.md` that `summarize.py --out` writes.
7. A malformed or truncated run is shown as a warning card with its path, not as a
   broken page and not silently omitted.

### History preservation requirements

These are mandatory, not recommendations:

- Existing `results/` content, including nested roots and their `runs.csv`, is
  read-only input. No command or web action rewrites, renames or deletes it.
- A run is identified by `(root, run_id)`; duplicate run ids in different roots are
  both visible.
- New run ids are unique; a same-second run receives a suffix and never overwrites
  an existing file.
- Legacy records without `schema_version`, `meta` or `status` are adapted in memory;
  the UI labels them `legacy` and shows the derived fields.
- Rows produced before a cancellation or crash are preserved through the journal and
  surfaced as a `partial` or `cancelled` run with an explicit status.
- The web interface can export a single run and the whole history root as a backup.
- The history index is derived and rebuildable; deleting it does not lose runs.
- A JSON run record is canonical; `runs.csv` is a rebuildable export.

### Compare configurations

The comparison view reproduces the semantics the project already trusts:

- median across repetitions, not a single value;
- min/max spread and a warning when spread is above 10%;
- `mtp_acc` shown next to `decode_tps`, never alone;
- A/B arms grouped by `variant` and compared against the first arm;
- contention probe shows `idle`, `interference-busy` and the delta with the same
  verdict wording as `ab.py`.

### Comparability and metric semantics

- `mtp_acc` is a ratio, not a throughput. It is shown next to `decode_tps` and is
  never plotted on a tok/s axis.
- `health_ok` is boolean; `cache_hit_tps` is an approximation and is labelled as
  such. `decode_tps` is only comparable at the same context depth and generated
  token count.
- Before a comparison, the UI lists differences in suites, depths, prefill sizes,
  repeat count, prompt size, engine build and speculative-decoding settings. It does
  not block the comparison; it states why the numbers may not be comparable.
- A run with `cache_bust=False`, a low-confidence spread warning or a `partial`
  status is visually flagged wherever it appears in a comparison.
- Unknown metric names from a future or vendor-specific case are rendered
  generically with their raw unit from `metric`; the frontend does not keep a
  hardcoded metric whitelist.

### Input normalization and mode validation

- Comma strings and arrays are accepted for `tests`, `depths` and `pp_sizes`.
- A target may be a preset name, `host:port` or a structured object with its own
  key variable, path prefix and model.
- Numeric inputs are bounded: `repeat >= 1`, `timeout >= 1`, depths and sizes
  positive, temperatures finite. Invalid values fail validation with the field name.
- `llama-bench` mode currently still requires a resolved target because that is the
  existing exit behavior; the first release preserves it and documents the
  limitation. A later change must update the CLI, both clients and the golden test.
- A custom suite path is allowed on the CLI. The web accepts suite names from
  `tests/` and repository-relative paths only; this is a security deviation, listed
  below.

### Documented client deviations

The clients are functionally identical. The following differences are deliberate
security restrictions of the web server; the CLI remains the unrestricted tool.

| Capability | CLI | Web | Reason |
|---|---|---|---|
| Arbitrary config path per run | `--config PATH` | whitelisted profile or startup config | prevent arbitrary file reads |
| Arbitrary suite path | `--tests PATH` | built-in or repository-relative path | prevent arbitrary file reads |
| Arbitrary A/B spec | `--spec PATH` | whitelisted spec file | specs execute shell templates |
| Arbitrary results directory | `--out PATH` | under a configured results root | prevent writes outside the sandbox |
| Literal API key | `--api-key` | requires `--allow-literal-key` and confirmation | avoid accidental key exposure |
| Remote bind | not applicable | requires `--allow-remote` | no authentication |

An operator who needs unrestricted paths uses the CLI. The web is for the common,
 safe workflow.

### Inspect and edit presets and suites

Read-only in the first delivery: list presets and suites with their contents.
Optionally, a later increment adds an editor that writes `presets/targets.json` and
`tests/*.json` behind an explicit `--allow-config-write` server flag. The plan keeps
this separate so the first delivery cannot corrupt a working configuration.

## Identical defaults, enforced

The web form initializes from:

1. `GET /api/options` — canonical defaults and types;
2. `GET /api/config` — resolved config file values and source path;
3. the last used values, stored in browser local storage, only after the user has
   explicitly run something.

The initial state of the web form must equal the plan produced by the CLI with the
same config file and no flags. When a profile is selected, the selected profile is
the effective config for both sides of the comparison. The test
`test_web_initial_plan_equals_cli_default_plan` builds both and compares them field
by field. A new default added to the registry without updating a client fails the
parity test.

## Reliability requirements

- **Single measurement lock across clients.** A CLI, TUI or web run acquires the same
  advisory lock; a second run is refused with the holder's identity.
- **Atomic persistence.** Run JSON is written through a temporary file, `fsync` and
  `os.replace`; CSV append runs under a writer lock. A crash never leaves a
  half-written run in place of a good one.
- **Journaled long runs.** Rows are appended to a per-job journal as they arrive;
  cancellation and crash recovery produce an explicit `cancelled` or `partial` run.
- **No overwrite.** Run ids are unique; existing files are never replaced.
- **Recovery on startup.** Stale locks and temporary files are inspected; journals
  left by a crash are finalized; a live lock is never removed.
- **Bounded server.** Request body, query length, history page, raw-row page, SSE
  clients, event buffer and socket idle time all have limits. A slow SSE consumer is
  disconnected instead of growing memory.
- **Trust boundary without login.** Loopback bind by default; Host, Origin and
  fetch-site validation; JSON content type; per-process request token; no external
  assets; key redaction.
- **Graceful shutdown.** The server stops accepting requests, flushes journals and
  either cancels or detaches jobs without leaving a corrupt result.
- **Engine degradation.** Missing `/health`, `/props`, `/tokenize` or `/v1/models` is a
  capability state, not a crash; the UI shows which measurements are unavailable or
  derived.
- **Offline-first UI.** No external fonts, scripts or styles; the system font stack
  is the default.

## Behavior that must be preserved exactly

- `bench.py` with no arguments and no config prints help and the explanation, exits
  `2`.
- `--list-tests` and `--list-targets` print and exit `0` without running anything.
- `--dry-run` prints the resolved JSON plan and exits `0`.
- A failed case produces a row with `value=0` and an `error=...` detail rather than
  aborting the whole run, as today.
- The CSV header and row order are unchanged.
- `summarize.py` markdown format is unchanged, including the `⚠` marker and the
  trailing explanation lines.
- `ab.py` alternates arms by round and prints the same aggregate block.
- `hammer.py` reports `done: ok=<n> errors=<n>`.
- `install.sh` still installs `pb` and `pb-summarize`; new `pb-tui` and `pb-web`
  launchers are additive and optional.
