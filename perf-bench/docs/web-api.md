# Web backend API

The backend is a dependency-free Python HTTP server. It serves the static frontend
and a JSON API over the same core used by the CLI. Base path: `/api`. The frontend
and API are same-origin, so there is no CORS layer.

Start:

```bash
python3 web.py --config perf-bench.json --host 127.0.0.1 --port 8765
```

## Conventions

- Request and response bodies are UTF-8 JSON unless stated otherwise.
- Field names are `snake_case` and match the option registry, so a plan built from
  an API body is the same object the CLI builds.
- All timestamps are ISO 8601 with local timezone offset.
- Unknown fields in a request body are rejected with `400`; silent acceptance makes
  typos look like working options.
- Mutating requests require `Content-Type: application/json`, a same-origin `Origin`
  or `Sec-Fetch-Site`, and the per-process request token delivered in the page as
  `X-Perf-Bench-Token`. A cross-site page cannot read the token, and a simple HTML
  form cannot send the JSON content type.
- The `Host` header must match the bind address or an allowed name; this blocks DNS
  rebinding against a localhost server.
- Limits: request body 1 MiB, query string 8 KiB, history page 500 runs by default,
  raw rows 5000 per page, 64 SSE clients, 2000 buffered events per job. A limit
  breach returns `413` or `429`, never an unbounded allocation.
- Errors have a stable shape:

```json
{
  "error": {
    "code": "invalid_plan",
    "message": "--model is required unless dry_run is true",
    "details": {"field": "model"}
  }
}
```

| Status | Meaning |
|---|---|
| `200` | success |
| `202` | job accepted |
| `400` | malformed body or invalid plan |
| `404` | unknown run, job or suite |
| `405` | wrong method |
| `409` | a benchmark is already running or queued, or a run id is taken |
| `413` | request body or page size too large |
| `422` | syntactically valid but semantically invalid input |
| `429` | too many SSE clients or requests |
| `503` | history root unavailable |
| `500` | unexpected server error |

## Endpoint index

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | liveness, version, active job count |
| `GET` | `/api/options` | canonical option registry, defaults, enums |
| `GET` | `/api/config` | resolved config path, values, effective form defaults, roots and profiles |
| `GET` | `/api/profiles` | whitelisted configuration profiles |
| `GET` | `/api/ui-settings` | persisted column visibility and widths |
| `POST` | `/api/ui-settings` | save the normalized UI settings document |
| `GET` | `/api/roots` | configured history roots and index state |
| `GET` | `/api/diagnostics` | capability probes and recent server errors |
| `GET` | `/api/targets` | presets and their normalized target fields |
| `GET` | `/api/suites` | built-in and custom suite summaries |
| `GET` | `/api/suites/{name}` | one suite definition |
| `GET` | `/api/models` | live model list using an environment key |
| `POST` | `/api/models` | live model list using a literal key in the body |
| `POST` | `/api/plan` | resolved plan (web equivalent of `--dry-run`) |
| `POST` | `/api/runs` | start a benchmark or llama-bench job |
| `GET` | `/api/active` | running/queued job plus the persistent run queue |
| `GET` | `/api/queue` | persistent run queue state and item results |
| `POST` | `/api/queue/add` | append `{run: ...}` (same body as `/api/runs`) to the queue |
| `POST` | `/api/queue/remove` | drop a queued item by `id` (running items stay) |
| `POST` | `/api/queue/clear` | empty the queue (running item stays) |
| `POST` | `/api/queue/start` | arm the queue and start the first item when idle |
| `GET` | `/api/jobs` | active and recent in-memory jobs |
| `GET` | `/api/jobs/{id}` | job status, plan, counters |
| `GET` | `/api/jobs/{id}/events` | server-sent event stream |
| `POST` | `/api/jobs/{id}/cancel` | cooperative cancellation |
| `GET` | `/api/runs` | history from all configured roots |
| `GET` | `/api/runs/{root}/{id}` | one run with rows and derived metrics |
| `GET` | `/api/runs/{root}/{id}/rows` | paginated rows |
| `GET` | `/api/runs/{root}/{id}/export` | download CSV or JSON |
| `GET` | `/api/roots/{root}/export` | download a history root as an archive |
| `GET` | `/api/summary` | pivot, same semantics as `summarize.py` |
| `POST` | `/api/summary` | write a markdown summary file |
| `GET` | `/api/ab/specs` | whitelisted A/B spec files |
| `POST` | `/api/ab/plan` | resolved A/B plan |
| `POST` | `/api/ab/runs` | start an A/B or contention job |
| `POST` | `/api/hammer/runs` | start a load generator job |

`GET /api/jobs/{id}/events` is described under [Streaming](#streaming).

## Options schema

`GET /api/options` is the contract the frontend renders forms from.

```json
{
  "version": 1,
  "defaults": {
    "host": "127.0.0.1",
    "port": 8080,
    "scheme": "http",
    "path_prefix": "",
    "targets": [],
    "model": "",
    "api_key_env": "",
    "api_key": "",
    "tests": ["full"],
    "tag": "",
    "depths": [1024, 8192, 32768],
    "pp_sizes": [512, 2048, 8192],
    "prompt_tokens": 8000,
    "out": "/repo/results",
    "gpu": "auto",
    "repeat": 3,
    "timeout": 600,
    "llama_bench": "",
    "gguf": "",
    "bench_args": "",
    "dry_run": false
  },
  "groups": [
    {
      "name": "target",
      "label": "Target",
      "options": [
        {
          "name": "host",
          "flag": "--host",
          "type": "string",
          "default": "127.0.0.1",
          "help": "server host",
          "required": false
        }
      ]
    }
  ],
  "enums": {
    "scheme": ["http", "https"],
    "gpu": ["auto", "off"]
  },
  "suites": [
    {"name": "health", "description": "Server reachability and model listing."}
  ]
}
```

The same registry drives `argparse`, so a field cannot be added to the API without
appearing on the command line, and the reverse.

## Run queue

The run queue lives in `.run-queue.json` next to the repository (override with
`PERF_BENCH_QUEUE`), so it survives a page refresh, navigation and a server
restart. `POST /api/queue/add` validates the request like `/api/runs` and stores it
privately; public items never include the request body (it may hold `api_key`).

An item carries `id`, `model`, `target`, `tests`, `tag`, `note`, `job_id`, `run_id`,
`state` (`queued`, `running`, `done`, `failed`), `decode_tps`, `prefill_tps`,
`mtp_acc`, `health_ok`, `error`, `created`, `started`, `finished`.

- `POST /api/queue/start` sets `active: true`, starts the first queued item when the
  bench is idle and returns `started: false` when a job or external lock is holding
  the bench (the queue stays armed). The backend worker thread ticks every 2 s: it
  reconciles running items of finished jobs, marks items lost across a restart as
  `failed · interrupted`, disarms once nothing is queued or running, and starts the
  next queued item as soon as the bench is free.
- One benchmark job runs at a time; each finished item records its metrics from the
  run rows. Cancelling a benchmark job disarms the queue (queued items remain until
  the user starts the queue again). `GET /api/active` returns `busy`, the active job
  and the queue state so the UI can disable launch buttons and re-attach.

## UI settings

`GET /api/ui-settings` returns:

```json
{
  "version": 1,
  "tables": {
    "history": {"columns": ["select", "run", "when"], "widths": {"when": 180}},
    "compare": {"columns": ["test", "metric"], "widths": {"metric": 140},
                "sort": "depth", "order": "desc", "pageSize": 50}
  }
}
```

`POST /api/ui-settings` accepts the same shape, clamps widths to 40-1200 px and
writes it atomically. The default path is
`$XDG_CONFIG_HOME/perf-bench/ui-settings.json` (or
`%APPDATA%\perf-bench\ui-settings.json`), overridable with `--ui-settings` or
`PERF_BENCH_UI_SETTINGS`. The document is user preference data, not benchmark
history; corrupt or missing files fall back to empty defaults.

## Models

`GET /api/models`:

| Query | Required | Description |
|---|---|---|
| `scheme` | no | default `http` |
| `host` | yes | target host |
| `port` | yes | target port |
| `path_prefix` | no | URL prefix before `/v1` |
| `api_key_env` | no | environment variable name resolved server-side |
| `timeout` | no | seconds, default `15` |

Response:

```json
{
  "target": "http://127.0.0.1:8080",
  "models": [
    {"id": "Qwen3.8-27B-MTP", "owned_by": "llama-swap", "created": 1764000000}
  ],
  "loaded": {"id": "Qwen3.8-27B-MTP", "build": "b4712", "ftype": "Q4_K_M"},
  "error": null
}
```

`loaded` is filled from `/props` when the server exposes it; absence is not an
error. A target that is down returns `200` with `models: []` and an `error` string,
so the UI can show an inline explanation instead of a failed page.

`POST /api/models` accepts the same fields plus `api_key` in the body, for parity
with `--api-key`. The key is used for that call only. It is not logged and not
stored.

## Plan (dry run)

`POST /api/plan` with a `RunRequest` returns the plan that would be executed:

```json
{
  "config": "/repo/perf-bench.json",
  "mode": "bench",
  "targets": [
    {
      "base": "http://127.0.0.1:8080",
      "scheme": "http",
      "host": "127.0.0.1",
      "port": 8080,
      "path_prefix": "",
      "model": "Qwen3.8-27B-MTP",
      "api_key_env": ""
    }
  ],
  "suites": ["full"],
  "tag": "",
  "depths": [1024, 8192, 32768],
  "pp_sizes": [512, 2048, 8192],
  "prompt_tokens": 8000,
  "repeat": 3,
  "timeout": 600,
  "gpu": "auto",
  "out": "/repo/results",
  "warnings": []
}
```

The keys `config`, `targets`, `suites`, `tag`, `depths`, `pp_sizes`, `repeat` and
`out` are the same keys and values the CLI prints for `--dry-run`. Additional keys
are additive. The parity test compares this subset exactly.

## Run request

`POST /api/runs` accepts:

```json
{
  "targets": ["local", {"host": "192.168.1.104", "port": 5908, "model": "Qwen"}],
  "host": "",
  "port": null,
  "scheme": "",
  "path_prefix": "",
  "model": "Qwen3.8-27B-MTP",
  "api_key_env": "PERF_BENCH_KEY",
  "api_key": "",
  "tests": ["health", "prefill", "decode"],
  "tag": "baseline",
  "depths": [1024, 8192],
  "pp_sizes": [512, 2048],
  "prompt_tokens": 8000,
  "out": "results",
  "gpu": "auto",
  "repeat": 3,
  "timeout": 600,
  "llama_bench": "",
  "gguf": "",
  "bench_args": "",
  "config": "perf-bench.json",
  "profile": "local-suite",
  "dry_run": false
}
```

- Empty strings and `null` mean "not set"; the normal resolution order applies.
- `targets` may contain preset names, `host:port` strings and structured target
  objects. A structured target keeps its own `api_key_env`, `path_prefix`, `scheme`
  and `model`.
- `config` and `profile` are alternative ways to select a whitelisted configuration
  file. They are resolved with `realpath` and must be under the repository root or
  `--profile-dir`. The CLI keeps its unrestricted `--config`.
- `out` is resolved inside a configured results root; `..` and absolute paths
  outside it are rejected. The CLI keeps its unrestricted output path.
- `api_key_env` is the preferred way to pass a key. `api_key` is accepted only when
  the server runs with `--allow-literal-key`, produces a warning and is never
  persisted or echoed.
- Two runs started in the same second receive different run ids; `run_id` in the
  response is the final, collision-free id.

Response `202`:

```json
{
  "job_id": "j-20261129-131545-a1b2",
  "run_id": "20261129-131545-a1b2",
  "mode": "bench",
  "plan": {"targets": ["..."], "suites": ["health", "prefill", "decode"]},
  "events_url": "/api/jobs/j-20261129-131545-a1b2/events"
}
```

If `dry_run` is true, `POST /api/runs` returns `200` and no job; clients should
prefer `/api/plan` for that.

## Job lifecycle

States: `queued`, `running`, `completed`, `failed`, `cancelled`, `partial`.

`GET /api/jobs/{id}`:

```json
{
  "job_id": "j-20261129-131545-a1b2",
  "run_id": "20261129-131545-a1b2",
  "status": "running",
  "mode": "bench",
  "created_at": "2026-11-29T13:15:45+03:00",
  "started_at": "2026-11-29T13:15:46+03:00",
  "finished_at": null,
  "progress": {
    "suites_done": 0,
    "suites_total": 1,
    "cases_done": 3,
    "cases_total": 12,
    "rows": 4
  },
  "journal": "/repo/results/.job-20261129-131545-a1b2.jsonl",
  "plan": {"targets": ["..."], "suites": ["full"], "repeat": 3},
  "result": null,
  "error": null
}
```

On success, `result` contains `run_id`, `root`, row count, JSON path, CSV path and a
compact metric summary. On failure, `error` has the same `{code, message}` shape as
HTTP errors.

- A benchmark acquires the cross-client lock. If another CLI, TUI or web run holds
  it, the request returns `409` with code `benchmark_busy`, the holder's client,
  host, pid and run id. A queued job is reported as `queued`, never silently run.
- Rows are appended to the journal as they are produced. A cancel or crash finalizes
  the journal as `cancelled` or `partial`, preserving the rows that were measured.
- On server restart, journals without a live lock are recovered; jobs that were only
  in memory are reported as `unknown` with a pointer to their journal, not as
  completed.
- A/B and contention jobs own child processes. Cancel sends teardown and kills the
  recorded process group before finalizing the journal.
- The load generator is separate: it may run alongside a benchmark only when the
  operator explicitly enables that combination, because that is the purpose of a
  contention probe.

## Streaming

`GET /api/jobs/{id}/events` returns `text/event-stream`.

```
event: status
data: {"seq": 0, "status": "running", "run_id": "20261129-131545"}

event: log
data: {"seq": 1, "ts": "2026-11-29T13:15:46+03:00", "level": "info", "message": "target http://127.0.0.1:8080 model=Qwen3.8-27B-MTP"}

event: row
data: {"seq": 2, "row": {"test": "health/ping", "phase": "health", "depth": 0, "metric": "health_ok", "value": 1}}

event: progress
data: {"seq": 3, "cases_done": 4, "cases_total": 12, "rows": 5}

event: done
data: {"seq": 20, "status": "completed", "run_id": "20261129-131545", "rows": 24, "json": "/repo/results/run-20261129-131545.json", "csv": "/repo/results/runs.csv"}
```

- The server keeps a bounded buffer (default 2000 events). A reconnect with
  `Last-Event-ID` replays from the next sequence number; if the buffer has rolled
  past that point, the server sends a `reset` event and the client re-fetches the
  job and history.
- Each subscriber has its own bounded queue. If a client cannot keep up, the server
  disconnects it instead of growing memory; the client reconnects with
  `Last-Event-ID` or falls back to polling.
- At most 64 SSE clients are served by default; beyond that the server returns
  `429`.
- A comment line `: keep-alive` is sent every 15 seconds so a proxy does not close
  an idle stream. An idle socket is closed after `--socket-timeout`.
- The stream closes after `done`, `failed`, `cancelled` or `partial`.
- Polling fallback: `GET /api/jobs/{id}?since_seq=N` returns status plus events after
  `N`, for clients that cannot use SSE.

## History

`GET /api/runs` scans every configured history root recursively for
`run-*.json` (not `runs.csv`) so each entry is a complete run. This includes nested
roots such as `results/fusion-decode-sweep/`. Legacy files without metadata derive
the fields from rows. A run is addressed by `(root, run_id)`.

| Query | Description |
|---|---|
| `root` | history root name; repeatable or comma-separated; default all |
| `tag` | exact tag filter |
| `model` | substring, case-insensitive |
| `target` | substring |
| `suite` | a suite name present in the run |
| `status` | `completed`, `failed`, `cancelled`, `partial`, `legacy`, `unknown` |
| `since`, `until` | ISO dates |
| `q` | free text over run id, tag, model, target, engine |
| `limit`, `offset` | pagination, default `50` and `0`, maximum `500` |
| `sort` | `ts`, `prefill_tps`, `decode_tps`, `mtp_acc`, default `ts` |
| `order` | `asc` or `desc`, default `desc` |

Response item:

```json
{
  "root": "results",
  "run_id": "20261129-131545",
  "ts": "2026-11-29T13:15:45",
  "tag": "baseline",
  "target": "http://127.0.0.1:8080",
  "model": "Qwen3.8-27B-MTP",
  "suites": ["full"],
  "status": "completed",
  "schema_version": 2,
  "engine": "b4712 | Q4_K_M",
  "rows": 24,
  "metrics": {
    "health_ok": 1,
    "prefill_tps": 870.7,
    "decode_tps": 66.3,
    "mtp_acc": 0.586,
    "cache_hit_tps": 0,
    "max_spread_pct": 4.3
  },
  "warnings": []
}
```

`GET /api/runs/{root}/{id}` returns the list item plus `meta`, `gpu`, `raw_rows` (or
a `rows_url`) and a pivot:

```json
{
  "pivot": [
    {
      "test": "tg", "phase": "decode-warm", "depth": 1024, "metric": "decode_tps",
      "median": 66.3, "min": 64.9, "max": 67.1, "spread_pct": 3.3, "n": 3
    }
  ],
  "warnings": [
    {"kind": "cache_bust", "message": "prefill rep had cache_n above 20%"}
  ]
}
```

`GET /api/runs/{root}/{id}/rows?offset=0&limit=500` returns rows in file order; the
maximum page is 5000 rows. The export endpoint streams `text/csv` with the exact
`report.FIELDS` header, or `application/json` with the raw run document. Downloads
use `Content-Disposition: attachment` with a sanitized filename.

`GET /api/roots` returns:

```json
{
  "roots": [
    {"name": "results", "path": "/repo/results", "runs": 42, "skipped": 0, "index": "ready", "writable": true},
    {"name": "archive/fusion", "path": "/repo/archive/fusion", "runs": 8, "skipped": 1, "index": "ready", "writable": false}
  ],
  "warnings": [{"path": "/repo/results/run-broken.json", "reason": "truncated JSON"}]
}
```

`GET /api/roots/{root}/export` returns a tar archive of the root for backup. It is
disabled when the root is marked read-only or the archive would exceed the configured
size limit.

History preservation rules:

- Existing files are read-only; no endpoint rewrites, renames or deletes them.
- Duplicate `run_id` values in different roots are distinct; the UI shows the root.
- A malformed run is listed under `warnings` and skipped, never deleted.
- The index is derived and rebuildable; deleting its cache does not lose runs.
- `runs.csv` is not used as the source of truth.

## Summary and comparison

`GET /api/summary` has the same parameters as `summarize.py`:

| Query | Default |
|---|---|
| `group_by` | `tag,model` |
| `metric` | all |
| `last` | unlimited |
| `runs` | optional comma list of run ids |
| `format` | `json` or `markdown` |

JSON response:

```json
{
  "labels": ["baseline | Qwen3.8-27B-MTP", "rdna | Qwen3.8-27B-MTP"],
  "keys": [
    {
      "test": "tg", "phase": "decode-warm", "depth": 1024, "metric": "decode_tps",
      "cells": [
        {"label": "baseline | Qwen3.8-27B-MTP", "median": 66.3, "spread_pct": 3.3, "n": 3, "best": true},
        {"label": "rdna | Qwen3.8-27B-MTP", "median": 61.2, "spread_pct": 0.7, "n": 3, "best": false}
      ]
    }
  ],
  "markdown": "| test | phase | depth | metric | ... |"
}
```

`POST /api/summary` accepts `{"group_by": "tag,model", "metric": "decode_tps",
"last": 6, "runs": [], "roots": [], "out": "summary.md"}` and writes the markdown
inside the results root. It returns the path and a list of comparability warnings
(suites, depths, repeat count, prompt size, engine build differ). The warnings do
not block the write; they are returned so the UI can display them.

## A/B and contention

`GET /api/ab/specs` lists `ab*.json` files under the repository root and `specs/`
with `name`, `path`, `mode` (from the presence of `arms` or `interference`) and a
short summary. Site-specific specs stay gitignored as today.

`POST /api/ab/plan` with `{spec, reps, rounds, gen, prompt_tokens, port,
ready_timeout, timeout, out, tag}` returns the resolved command plan and a warning
that the spec contains shell templates.

`POST /api/ab/runs` accepts the same body plus `mode: "ab" | "probe"`. Because A/B
specs execute shell templates, the request accepts only a spec **name from the
whitelist**, never inline shell content. Response is `202` with a job id and the
same streaming contract.

## Load generator

`POST /api/hammer/runs` accepts the hammer fields and returns `202`. It uses an
in-memory stop event and reports counters through a job:

```json
{
  "job_id": "j-hammer-...",
  "status": "running",
  "url": "http://127.0.0.1:8080/v1/chat/completions",
  "model": "other-model",
  "concurrency": 2,
  "duration": 600,
  "ok": 0,
  "errors": 0
}
```

The load generator writes no benchmark result files. It is for contention, not for
recording metrics.

## Configuration, profiles and filesystem safety

- The server reads configuration once at startup with the same search order as the
  CLI. `GET /api/config` returns the path, the non-secret values and a list of
  environment variable names referenced by targets. It never returns the values of
  those environment variables.
- `GET /api/profiles` lists configuration files under the repository root and
  `--profile-dir`. A run may select one with `profile` or `config`; the resolved real
  path must remain under an allowed directory. Arbitrary paths are rejected.
- `out` and summary paths are resolved under a configured results root; symlinks
  that escape it are rejected.
- Suite reads are limited to `tests/` and explicit repository-relative paths.
- Static files are served only from the static directory; `..`, encoded traversal,
  hidden files and absolute paths are rejected. Symlinks are resolved with
  `realpath` before the containment check.
- Request body limit defaults to 1 MiB. SSE buffers and subscriber queues are
  bounded; slow clients are disconnected.
- A literal `api_key` is redacted from every log line and accepted only with
  `--allow-literal-key`; use `api_key_env` in shared setups.
- The server prints a warning when bound to a non-loopback address. Remote binding
  requires `--allow-remote`; there is still no authentication, so this is for a
  trusted network only.
- `GET /api/diagnostics` returns capability probes, the last N server errors and the
  contents of `GET /api/roots` warnings, with secrets removed.

## Server flags

| Flag | Default | Meaning |
|---|---|---|
| `--config` | auto | config file for defaults and presets |
| `--profile-dir` | empty | additional whitelisted configuration directory |
| `--host` | `127.0.0.1` | bind address |
| `--port` | `8765` | bind port; `0` chooses an ephemeral port for tests |
| `--results-root` | `<repo>/results` | history root; repeatable |
| `--queue-depth` | `0` | `0` rejects a second benchmark with `409`; `1` queues one |
| `--job-buffer` | `2000` | events kept per job |
| `--max-sse-clients` | `64` | maximum concurrent event streams |
| `--socket-timeout` | `60` | idle connection timeout in seconds |
| `--max-body-bytes` | `1048576` | request body limit |
| `--allow-remote` | off | required for a non-loopback bind |
| `--allow-literal-key` | off | permits a literal API key in a request body |
| `--allow-config-write` | off | reserved for the later presets and suites editor |
| `--no-browser` | off | do not open a browser at startup |
| `--allow-benchmark-with-load` | off | permit the load generator alongside a benchmark |
