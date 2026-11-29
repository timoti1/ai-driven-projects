# Implementation status

The first implementation of the planned architecture is in place. This page maps
the plan to the code and records deliberate gaps so the next increment is explicit.

## Implemented

| Area | Code | Notes |
|---|---|---|
| Option registry and defaults | `perfbench/options.py` | Drives CLI flags, web schema and TUI fields |
| Config discovery and presets | `perfbench/config.py` | Same search order as before |
| Plan validation | `perfbench/plan.py` | Targets, suites, depths, repeat, timeout, out |
| Atomic results and CSV | `perfbench/results.py` | Temp file + `fsync` + `os.replace`, writer lock |
| Unique run ids | `perfbench/results.py` | Same-second collisions get a suffix |
| Journal and recovery | `perfbench/journal.py` | `.job-<id>.jsonl`, recovered as `partial` |
| Cross-client locks | `perfbench/locking.py` | Benchmark and writer lock files |
| Runner | `perfbench/runner.py` | Shared by CLI, TUI, web; cancellation checks |
| History | `perfbench/history.py` | Recursive multi-root scan, legacy adapters, warnings |
| Summary | `perfbench/summary.py` | Median, spread, best value, markdown |
| Model discovery | `perfbench/models.py` | `/v1/models` and `/props` |
| Jobs and SSE | `perfbench/jobs.py` | Lifecycle, bounded events, cancel, hammer job |
| CLI | `perfbench/clients/cli.py` | Existing flags, exit codes, dry-run shape |
| Web API | `perfbench/clients/web/server.py` | Endpoints from the API document |
| Web UI | `perfbench/clients/web/static/` | Run, History, Detail, Compare, A/B, Load, Targets, Suites, About |
| Terminal UI | `perfbench/clients/tui/app.py` | Curses, ANSI/plain fallback for piped input |
| Compatibility shims | `lib/*.py` | Re-export the moved core modules |

## Verified

- 40 automated tests pass with no third-party packages:
  `python3 -m unittest discover -s tests/python -v` or `make test`.
- The CLI still prints usage and exits `2` with no arguments, lists suites and
  targets, and emits the legacy dry-run shape.
- A CLI run against a fake OpenAI-compatible server writes run JSON and CSV.
- The web API runs a benchmark, streams events, lists history, opens a detail,
  exports CSV and finds nested `results/fusion-*` roots.
- Existing result files are read without modification; the test hashes them before
  and after indexing.
- A second benchmark is rejected by the cross-client lock.
- Journals left by a crash are recovered as `partial`.
- `tui.py --plain` sets fields, runs the same plan and saves the same artifacts.
- `web.py` serves the UI and API on loopback; the static page has no external assets.

## Deliberate gaps for the next increment

| Gap | Current behavior | Next step |
|---|---|---|
| Queue depth | A second benchmark is rejected with `409`; it is not queued | Add a small queue or keep the explicit rejection |
| Per-subscriber SSE backpressure | The event buffer and client cap exist; a slow client is not individually throttled | Per-subscriber bounded queue and disconnect |
| A/B cancellation | The job kills the child process group, but spec teardown is not verified | Run spec teardown explicitly and report orphan processes |
| Browser end-to-end test | Manual checklist only | Optional Playwright smoke suite |
| Schema migration | Reader accepts legacy and versioned records; no migration command | Add a copy-only migration command if a breaking change appears |
| Config profile writing | Read-only profiles | `--allow-config-write` editor |
| Dynamic metric presentation | Detail shows pivot rows; unknown metrics appear generically | Add unit-aware charts and metric metadata |
| Table component | History, compare, detail and targets share `DataTable` with filters, pagination and persisted layout | Add server-side pagination for very large histories |
| UI preference scope | Preferences are shared per user across browsers | Add an optional per-browser namespace if needed |
| Compare phase default | `phase` stays visible because spec-decode rows depend on it; it is hideable and persisted | Add a compact default preset for users who only compare simple sweeps |

## How to run

```bash
make test
python3 bench.py --target local --model MODEL --tests health
python3 tui.py
python3 web.py --config perf-bench.json
```

The web server binds `127.0.0.1:8765` by default. It has no authentication; do not
bind it to a non-loopback address without `--allow-remote` on a trusted network.
