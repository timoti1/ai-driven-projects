# Architecture

## Current state

The harness is a set of scripts over a small `lib/` package:

```
bench.py          argparse, config search, target resolution, execution, saving
ab.py             argparse -> lib/ab.py
hammer.py         argparse, threading load generator
summarize.py      argparse, CSV pivot
lib/engine.py     Probe: HTTP calls, measurement cases, llama-bench parser
lib/prompt.py     deterministic prompt construction and tokenizer calibration
lib/ab.py         A/B alternation, contention probe, GPU sampler, shell templates
lib/report.py     rows -> run JSON, runs.csv, console formatting
lib/util.py       config reading, logging, GPU snapshots
tests/*.json      benchmark suite definitions
presets/          target presets
results/          run JSON files and runs.csv
```

The measurement core is sound and stays. The problems that block a second and a
third client are structural:

- `bench.py` mixes argument parsing, default resolution, orchestration, logging and
  persistence. There is no callable "run this plan" function.
- Defaults are hardcoded inside `main()` and inside the parser help strings. A web
  form cannot discover them, and a refactor can silently change one client.
- `summarize.py` contains the only pivot implementation. A web history page would
  duplicate it and drift.
- `util.log()` is a global print. A TUI or an SSE stream cannot receive structured
  progress without replacing the sink.
- There is no job model: a run is a blocking process, so a browser request cannot
  start it without hanging.
- Result reading does not exist as a library function; only writing does.

## Target structure

```
perf-bench/
├── bench.py                       # CLI entry, thin compatibility shim
├── ab.py                          # CLI entry, thin compatibility shim
├── hammer.py                      # CLI entry, thin compatibility shim
├── summarize.py                   # CLI entry, thin compatibility shim
├── tui.py                         # TUI entry
├── web.py                         # web server entry
├── perfbench/                     # core package, no client dependencies
│   ├── options.py                 # canonical option registry and defaults
│   ├── config.py                  # config search and merge
│   ├── plan.py                    # request -> resolved RunPlan
│   ├── runner.py                  # execute a plan, emit events, save results
│   ├── jobs.py                    # job queue, lifecycle, cancellation, event buffer
│   ├── journal.py                 # append-only per-job row journal and recovery
│   ├── locking.py                 # cross-process benchmark and writer locks
│   ├── reporting.py               # Reporter protocol: log / row / progress / done
│   ├── results.py                 # atomic write of run JSON and runs.csv
│   ├── history.py                 # recursive multi-root discovery and index cache
│   ├── summary.py                 # pivot, spread flags, markdown rendering
│   ├── profiles.py                # whitelisted config profile discovery
│   ├── models.py                  # /v1/models and /props discovery
│   ├── engine.py                  # moved from lib/engine.py
│   ├── prompt.py                  # moved from lib/prompt.py
│   ├── ab.py                      # moved from lib/ab.py
│   ├── util.py                    # moved from lib/util.py
│   └── clients/
│       ├── cli.py                 # argparse built from options.py, prints events
│       ├── tui/
│       │   ├── app.py             # state machine and screens
│       │   ├── render.py          # curses / ANSI / plain renderers
│       │   └── screens.py         # run, history, detail, compare, targets
│       └── web/
│           ├── server.py          # ThreadingHTTPServer, static files, lifecycle
│           ├── api.py             # endpoint handlers
│           └── static/
│               ├── index.html
│               ├── styles.css
│               └── js/
│                   ├── app.js     # hash router
│                   ├── api.js     # fetch wrapper
│                   ├── state.js   # store and form state
│                   ├── format.js  # shared formatting and pivot helpers
│                   └── views/     # one module per screen
├── lib/                           # compatibility shims re-exporting perfbench
├── tests/                         # benchmark suite JSON, unchanged
├── tests/python/                  # automated tests (unittest)
├── presets/                       # target presets, unchanged
├── specs/                         # optional A/B spec location for the web UI
├── results/                       # unchanged data location
└── docs/                          # this plan
```

`lib/` remains as a compatibility layer so any local script or habit that imports
`lib.engine`, `lib.prompt`, `lib.report`, `lib.util` or `lib.ab` keeps working. The
shim modules contain imports and `__all__`, no logic.

## Layering rule

```
options -> config -> plan -> runner -> journal -> results
                              |           |
                         reporting      locking
                              |
                         CLI / TUI / web job events
```

- `perfbench/` must not import `perfbench.clients`.
- `clients/cli.py` owns `argparse` and exit codes.
- `clients/tui/` owns terminal rendering only.
- `clients/web/` owns HTTP only.
- All three call `plan.build()` and `runner.execute()`.
- A change to a benchmark case or a default is made once, in the core.
- Every client acquires the same benchmark lock before measuring and the same
  writer lock before touching `results/`. A client cannot bypass durability by
  being faster or by running in the same process.

## Canonical option registry

`perfbench/options.py` defines a list of `Option` records:

```python
Option(
    name="repeat",
    flag="--repeat",
    type="int",
    default=3,
    group="measurement",
    help="repeat count per measurement",
    min=1,
)
```

The registry is the source for:

- `clients/cli.py::build_parser()` — flags, types, defaults, help;
- `GET /api/options` — field names, defaults, types, enums, help;
- the TUI form and the web form — field rendering;
- the parity test — every option must appear in all three clients.

Flags that are not benchmark inputs are represented as capabilities, not options:

| CLI flag | Web equivalent |
|---|---|
| `--list-tests` | `GET /api/suites` |
| `--list-targets` | `GET /api/targets` |
| `--dry-run` | `POST /api/plan` |
| `--config` | server startup `--config`, shown by `GET /api/config` |

## Execution model

### CLI

`bench.py` builds a plan, creates a `ConsoleReporter`, calls `runner.execute(plan,
reporter)` and maps the outcome to an exit code. Behavior, output format and file
artifacts stay identical.

### TUI

The TUI runs in-process. It creates the same plan and a reporter that updates the
screen. A background thread executes the plan and posts events into a queue that the
renderer drains. Cancellation sets an event that the runner checks between test
cases and repetitions.

### Web

```
browser --POST /api/runs--> server --enqueue--> JobManager --thread--> runner
   ^                            |                    |
   |                            |                    +--> results/run-<id>.json
   +---- SSE /api/jobs/<id>/events ------------------+--> results/runs.csv
```

- `ThreadingHTTPServer` accepts requests; the benchmark runs in a worker thread so
  the HTTP request returns immediately with `202`.
- `JobManager` keeps an in-memory record and a bounded event buffer. Finished runs
  are discovered from `results/`; an in-flight job is journaled to
  `results/.job-<id>.jsonl`, and startup recovery turns a journal left by a crash
  into a run record with status `partial`.
- One benchmark runs at a time across all clients through the benchmark lock. A
  second web submission is either queued (`queue_depth=1`) or rejected with `409`,
  and a CLI or TUI run is refused by the same lock. A/B and contention jobs are
  benchmark jobs; the load generator (`hammer`) is a separate light job class.
- Cancellation is cooperative for loops and forceful for child processes: the
  runner checks a `threading.Event` before each suite case, each repetition and each
  A/B round, and A/B teardown kills the recorded process group. Network calls are
  bounded by the request timeout, so cancellation is not instantaneous.
- SSE subscribers have individual bounded queues. A slow subscriber is disconnected
  rather than allowed to grow the job buffer, and the client falls back to polling.
- The server enforces a maximum number of SSE clients and a socket idle timeout, so
  a vanished browser cannot hold a thread forever.

Durable artifacts are written atomically at completion, exactly as the CLI does
today, plus the journal used for crash inspection and recovery.

## Data model

### RunRequest

Everything a client can choose. Field names mirror the option registry. It is the
body of `POST /api/runs` and the resolved form state of the TUI.

### RunPlan

The normalized, validated result of `plan.build(request, config, presets)`:

```python
RunPlan(
    targets=[ResolvedTarget(base=..., model=..., api_key=..., ...)],
    suites=[Suite(name="full", path="tests/full.json", cases={...})],
    params={"depths": [1024, 8192, 32768], "pp_sizes": [512, 2048, 8192],
            "prompt_tokens": 8000, "repeat": 3, "force_depths": False,
            "force_pp": False},
    tag="",
    out_dir="/repo/results",
    gpu="auto",
    timeout=600,
    mode="bench" | "llama-bench" | "ab" | "probe" | "hammer",
    ...
)
```

`POST /api/plan` returns this plan serialized with the same keys the CLI
`--dry-run` prints today, plus normalized fields. The parity test compares both.

### RunRecord

`results/run-<id>.json` keeps its existing shape and gains optional metadata:

```json
{
  "schema_version": 2,
  "run_id": "20261129-131545-a1b2",
  "tag": "rdna-10.2",
  "root": "results",
  "status": "completed",
  "started_at": "2026-11-29T13:15:45+03:00",
  "finished_at": "2026-11-29T13:19:02+03:00",
  "meta": {
    "client": "web",
    "plan": {"tests": ["full"], "repeat": 3, "targets": ["..."], "model": "..."},
    "engine": "build 4712 | Q4_K_M",
    "perf_bench_version": "0.2.0",
    "config_profile": "perf-bench.json"
  },
  "rows": []
}
```

Old files without `schema_version`, `status`, `started_at` or `meta` are read by
deriving the missing values from `rows` and the filename. New writers never remove
existing keys. The CSV columns in `results/runs.csv` do not change; `report.FIELDS`
stays the contract. New run ids get a short random suffix when the timestamp is
already taken, so a run record is never overwritten.

### Row

Unchanged: `ts, tag, run_id, target, model, test, phase, depth, metric, value,
first_token_s, detail, gpu_delta_mb, repeat, variant, engine`.

## History preservation and durability

The repository already stores runs in more than one place: top-level
`results/run-*.json` and nested experiment roots such as
`results/fusion-decode-sweep/run-*.json`, each with its own `runs.csv`. History is
therefore a multi-root, recursive concept, not a single file scan.

Contract:

- **Read-only legacy data.** Existing files are never rewritten, renamed or
  deleted. The web reader adapts old records in memory.
- **Composite identity.** A run is `(root, run_id)`. Two roots may contain the same
  `run_id`; both remain visible and the API addresses them explicitly.
- **Recursive discovery.** Every configured root is walked for `run-*.json`,
  including nested directories, subject to depth and ignore rules for hidden and
  temporary files.
- **Derived index.** `history.py` may keep an in-memory index and an atomic,
  rebuildable cache file keyed by path, mtime and size. Deleting the cache is safe;
  it is never the source of truth.
- **Malformed input.** A truncated or unreadable run is skipped with a diagnostic
  entry in `/api/health`; it does not fail the page or disappear silently.
- **New ids.** The timestamp id gets a collision check and a suffix, so two runs in
  the same second cannot overwrite each other.
- **Atomic write.** Run JSON is written to a temporary file in the same directory,
  flushed and `fsync`-ed, then `os.replace`-d. CSV appends happen under a writer
  lock. A failed write leaves the previous file intact.
- **Journal.** The runner appends each row to `results/.job-<id>.jsonl` as it is
  produced. The finalizer converts the journal to the run record with status
  `completed`, `cancelled` or `partial`. Startup recovery finalizes journals left by
  a crash.
- **CSV is derived.** `runs.csv` is a convenience export. If it disagrees with the
  JSON, the JSON wins and the CSV can be rebuilt for that root.

## Cross-client coordination

A web-only single-job slot is insufficient: a CLI or TUI run can start at the same
moment and contaminate a measurement or append to the same CSV.

- `locking.py` provides an advisory file lock under the results root
  (`.perf-bench.lock`) with a recorded owner: pid, host, client, run id and start
  time.
- Every client acquires the benchmark lock for the duration of a measurement. A
  second client reports `benchmark_busy` and names the holder instead of waiting
  silently.
- A separate writer lock covers the short critical sections for run JSON and CSV.
  The benchmark lock is held for a long time; the writer lock only for the write.
- Locks are advisory and cross-platform. A lock whose owner process is gone is
  reclaimed after a bounded age check; a live lock is never removed.
- The load generator is not a benchmark and uses a separate marker. Running it
  alongside a benchmark is allowed only when the operator explicitly enables it,
  because that is the whole point of a contention probe.

## Schema and API versioning

- Run records carry `schema_version`; the first versioned writer emits `2`. The
  reader accepts `1` (legacy, no field) and `2`.
- Additive fields do not bump the major schema. Removing or reinterpreting a field
  requires a new version and a dual-reader period.
- The HTTP API is versioned by path only if a breaking change is unavoidable; until
  then, additions are backward compatible and the frontend declares the minimum API
  version it needs.
- Migrations, if ever needed, write new files and leave originals untouched.
- The supported Python range is 3.9 through 3.12, tested at both ends.

## Model discovery

`perfbench/models.py`:

- `list_models(base, api_key, timeout, path_prefix)` calls `GET
  {base}{path_prefix}/v1/models`, normalizes to `{id, owned_by, created}` and
  returns a structured error instead of raising.
- `loaded_model(base, ...)` calls `GET /props` when available and extracts the same
  identity fields `lib/ab.py::check_identity` already knows how to read.
- The function is used by `GET /api/models` (GET with environment key name) and
  `POST /api/models` (when a literal key must be sent in the body).
- API keys are resolved server-side from an environment variable name. A literal
  key is accepted for parity with `--api-key`, held only for the request, never
  written to results and never echoed back.

## Error and status model

| Layer | Representation |
|---|---|
| Core | `PlanError` for invalid input, `RunError` for execution failure, both with a code and a message |
| CLI | message to stderr, exit code `2` for usage/plan errors, `1` for run failure, `0` for success |
| TUI | status line plus an error dialog; state returns to editable |
| Web | JSON `{"error": {"code": "...", "message": "..."}}` with `400`, `404`, `409`, `413`, `500` |

## Security boundaries

There is no login in this scope, so the server is a local tool:

- bind `127.0.0.1` by default; `--host 0.0.0.0` requires an explicit
  `--allow-remote` flag and prints a warning;
- validate the `Host` header against the bind address and allowed names to prevent
  DNS rebinding;
- require a same-origin `Origin` or `Sec-Fetch-Site` on mutations, a JSON content
  type and a per-process request token delivered to the served page;
- static file serving is restricted to `perfbench/clients/web/static/` with
  real-path traversal and symlink rejection;
- suite and presets reads are restricted to `tests/`, `presets/` and the repo root;
- configuration profiles are selected from a whitelist; arbitrary paths are not
  accepted;
- A/B specs are selected from a whitelist of `ab*.json` files under the repository
  or `specs/`; spec bodies are **not** accepted from the browser, because an A/B
  spec contains shell templates. Editing a spec is a filesystem operation, not an
  API operation. This prevents the API from becoming a remote command executor;
- request bodies, query strings, history pages and raw-row pages are size-limited;
- no endpoint returns an environment variable value or a resolved API key; literal
  keys require an explicit server flag and are redacted from logs;
- response headers are same-origin, no CORS, `Content-Security-Policy` limited to
  self and the styles needed by the static page; no external font or script URLs.

## Compatibility contract

The following are public and must not break without a deliberate version bump:

1. `python3 bench.py <flags>` with every flag listed in
   [functional-spec.md](functional-spec.md).
2. Exit codes: `0` success, `1` execution failure, `2` usage or plan error.
3. `results/run-<id>.json` keys `run_id`, `tag`, `rows`, and the row fields.
   `schema_version` and the new metadata are additive.
4. `results/runs.csv` header and column order from `report.FIELDS`.
5. Suite JSON schema in `tests/` and `--tests health,prefill`, custom file paths.
6. Config search order and preset format.
7. `ab.py`, `hammer.py`, `summarize.py` flags and output.
8. `install.sh` and `install.ps1` launchers; adding `pb-tui` and `pb-web` is
   additive.
9. Existing runs, including nested roots and files without metadata, remain readable
   and are never modified.

## Non-goals for this delivery

- Replacing JSON/CSV with a database.
- Multi-user access control.
- Running benchmarks inside the web process for several users at once.
- Rewriting the measurement methodology, prompt construction or A/B alternation.
- Reusing `ai-tutor` backend code; only its design language is shared.
