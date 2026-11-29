# Terminal UI specification

The TUI is a third client over the same core: it builds the same `RunPlan`, calls
the same `runner.execute()` and reads the same history. It exists for interactive
work on a benchmark host, including over SSH, without a browser.

Entry point: `python3 tui.py` (also installed as `pb-tui`). It accepts the same
benchmark flags as `bench.py` for a non-interactive start, for example
`tui.py --config perf-bench.json --target local --tests full`.

## Portability and renderers

Python's `curses` module is in the standard library on Linux, macOS and WSL, but
not on native Windows Python. The TUI therefore has three renderers behind one
state machine:

| Renderer | Platform | Behavior |
|---|---|---|
| `curses` | POSIX terminals | full-screen panels, colors, function keys |
| `ansi` | Windows 10+ terminals | alternate screen via ANSI escapes, `msvcrt` for keys |
| `plain` | no TTY, dumb terminal, unsupported platform | line-oriented menu and prompts, still fully functional |

`PERF_BENCH_TUI` can force `curses`, `ansi` or `plain`. The default is selected from
the platform and `TERM`. The renderer only draws; all navigation and validation
live in the state machine, so behavior is identical across renderers.

## Layout

```
+------------------------------------------------------------------+
| perf-bench 0.2.0        target: local   job: idle   [q] quit     |
+----------------+-------------------------------------------------+
| Run            |  Benchmark                                      |
| History        |                                                 |
| Compare        |  Target   [local            ]  [m] models       |
| A/B            |  Model    [Qwen3.8-27B-MTP   ]                  |
| Load           |  Suites   [x] health  [ ] prefill  ...          |
| Targets        |  Tag      [baseline         ]                  |
| Suites         |  Repeat   [3]   Timeout [600]                   |
| Settings       |                                                 |
|                |  [Enter] run   [p] preview   [a] advanced       |
+----------------+-------------------------------------------------+
| status: ready    arrows move   tab next field   ? help           |
+------------------------------------------------------------------+
```

The left menu mirrors the web routes: Run, History, Compare, A/B, Load, Targets,
Suites, Settings. The top bar always shows the target, the active job and the
version. The bottom bar shows context-sensitive keys.

## Screens

### Run

- Fields in the same groups as the web form: profile, target, connection, model,
  suites, run settings, advanced.
- Target selection offers presets and custom `host:port`; `m` fetches
  `/v1/models` and opens a searchable model list. Free text remains possible.
- Suite selection is a checkbox list with descriptions.
- **Preview** shows the resolved plan in a scrollable panel: targets, suites,
  parameters, output path, warnings.
- **Run** switches to the live view. `Esc` cancels with a confirmation. If another
  client holds the benchmark lock, the status line names the holder and the run is
  not started.
- **Advanced** is a separate panel with depths, prefill sizes, prompt tokens, GPU
  mode, results directory, llama-bench executable, GGUF and extra args.
- Inline validation: the first invalid field is focused and its message is shown
  in the status line. No modal for a simple type error.

### History

- Table of runs: root, run id, timestamp, tag, model, suites, status, decode,
  prefill, spread. Status includes `legacy`, `partial` and `cancelled`.
- A root selector switches between all configured history roots and one root;
  nested experiment directories are first-class roots.
- Keys: `j/k` or arrows move, `Enter` opens detail, `f` opens filters, `o` sorts,
  `/` searches, `c` toggles selection for comparison.
- Filters are the same set as the web API: root, tag, model, target, suite, status,
  free text.
- A malformed run is listed with a warning glyph and a reason; it is never deleted.

### Detail

- Metadata header, headline metric cards as text, pivot table with spread warning,
  raw rows in a scrollable pane, `e` exports CSV, `E` exports JSON, `r` re-runs the
  same plan.
- `Tab` switches between Summary, Rows and GPU panes.

### Compare

- Select two or more runs from History or with a run-id prompt.
- Group-by and metric selectors.
- Pivot table with the same median and spread semantics as `summarize.py`.
- `s` saves `summary.md`; the status line shows the written path.

### A/B and Load

- A/B: whitelisted spec selector, mode `ab`/`probe`, fields for reps, rounds, gen,
  prompt tokens, port, timeouts and tag. The log pane streams the same lines as the
  CLI. Results show the aggregate table.
- Load: host, port, model, prompt, max tokens, concurrency, duration, timeout,
  temperature; live `ok`/`errors`/elapsed counters; `Esc` stops.

### Targets and Suites

Read-only lists with details; `u` fills the Run form from a target, `m` checks its
live models, `Enter` on a suite selects it on the Run form.

### Settings

Shows the resolved config path, history roots, version, available profiles,
suites and presets, the lock holder if any, and the renderer in use. It is
informational in the first delivery; configuration is edited in files, exactly like
the CLI.

## Key bindings

| Key | Action |
|---|---|
| `q` | quit, with confirmation while a job is running |
| `?` | help overlay with all keys for the current screen |
| `Tab` / `Shift+Tab` | next / previous field or pane |
| arrows, `j`/`k` | move within lists and tables |
| `Enter` | primary action (run, open, apply) |
| `Esc` | back, or cancel the running job after confirmation |
| `p` | preview plan |
| `m` | fetch model list |
| `a` | advanced options |
| `/` | search/filter |
| `c` | toggle compare selection |
| `s` | save markdown summary |
| `e` / `E` | export CSV / JSON |
| `r` | re-run |
| `Ctrl+L` | redraw |

Keys are shown in the footer only when valid for the current screen.

## State machine

```
Idle -> Editing -> Validating -> Queued -> Running -> Completed
                                            |  \-> Failed
                                            \----> Cancelled
Completed/Failed/Cancelled -> Editing (retry) | History
```

Events: `field_changed`, `plan_requested`, `plan_ready`, `run_requested`,
`job_event`, `job_done`, `cancel_requested`, `screen_changed`, `error`.

The state machine is pure and testable: it consumes events and returns a new state
plus a list of effects (calls to the core, file writes). The renderer draws the
state. This is what makes it possible to test the TUI without a terminal.

## Concurrency

The job runs in a worker thread. Events are pushed to a `queue.Queue`; the renderer
drains it on each tick (default 100 ms) so the interface stays responsive while the
benchmark is blocked on HTTP. Cancellation sets the same event the web job uses and
sends the same child-process teardown. The TUI acquires the same cross-client
benchmark lock as the CLI and web; only one benchmark runs at a time, for the same
measurement-integrity reason. `SIGWINCH` triggers a re-layout, and `SIGINT` asks for
confirmation while a job is running.

## Testing

- State machine tests with scripted event sequences and fake effects.
- Renderer tests: `plain` output is asserted line by line; `curses` and `ansi` are
  smoke-tested with a captured screen buffer where the environment allows it.
- A CI-friendly smoke test runs `PERF_BENCH_TUI=plain tui.py --help` and a
  scripted `plain` session that exits without touching the network.
- Manual checklist for a real terminal: resize, narrow width, long log lines,
  unicode model names, color-off mode.
