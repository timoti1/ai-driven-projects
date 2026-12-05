# Operations

The harness is a local tool: one operator, one machine, filesystem storage. There is
no database to back up and no user database to migrate. The operational surface is
the Python process, the results directory, the configuration files and the logs.

## Requirements

- Python 3.9 or newer on Linux, WSL, macOS or Windows. Python 3.9 and 3.12 are the
  tested endpoints of the supported range.
- No third-party Python packages for the CLI, TUI or web server.
- Read access to the suite, preset and configuration files; write access to the
  results root.
- A POSIX shell for A/B specs that use string templates; list-form templates work
  without one.
- A terminal that supports ANSI for the full-screen TUI; the plain renderer works
  everywhere.

## Installation

```bash
./install.sh                 # pb, pb-summarize; later also pb-tui and pb-web
./install.sh --uninstall
```

Windows:

```powershell
powershell -File install.ps1
```

The installers create launchers only. Configuration remains explicit:

- `perf-bench.json` for defaults;
- `presets/targets.json` for targets;
- `tests/*.json` for suites;
- `ab*.json` for A/B specs, kept out of version control when site-specific.

## Starting the web server

```bash
python3 web.py --config perf-bench.json
python3 web.py --config perf-bench.json --port 8765 --no-browser
```

Defaults: `127.0.0.1:8765`, results root `results/`, one active benchmark.

Relevant flags:

| Flag | Effect |
|---|---|
| `--config` | default configuration and presets |
| `--profile-dir` | additional directory of whitelisted config profiles |
| `--results-root` | root for history and exports; repeatable for multiple roots |
| `--host`, `--port` | bind address and port |
| `--allow-remote` | required for a non-loopback bind; still no authentication |
| `--queue-depth` | `0` rejects a second benchmark, `1` queues it |
| `--max-sse-clients` | maximum concurrent event streams |
| `--socket-timeout` | per-connection idle timeout |
| `--allow-literal-key` | permits a literal API key in a request body |
| `--allow-config-write` | reserved for the later presets and suites editor |
| `--no-browser` | do not open a browser at startup |

The server refuses to start if the results root is not writable, if the configured
port is occupied, or if a stale lock cannot be inspected safely. It prints the
resolved config path, results roots, bind address and version before accepting
requests.

## Running as a service

The tool is a foreground process. Use the service manager of the host; both
examples below are optional and not part of the repository.

Systemd user unit:

```ini
[Unit]
Description=perf-bench web
After=network.target

[Service]
Type=simple
WorkingDirectory=/path/to/perf-bench
ExecStart=/usr/bin/python3 web.py --config perf-bench.json --no-browser
Restart=on-failure
RestartSec=5
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=default.target
```

Windows: run `web.py` from Task Scheduler or a terminal multiplexer. The process
must have write access to the results root.

## A/B runs

A/B specs are shell templates, gitignored (`ab.*.json`); copy `ab.example.json` to
`ab.<site>.json` and fill in. The example uses `ssh` launches; for a local
multi-engine comparison (e.g. PolyStrata/Strata vs llama.cpp on the same host) drop
the `ssh` and use local commands instead.

- **Readiness signal.** `ready` must probe the endpoint that only returns 200 once
  the engine is actually loaded. For the PolyStrata/Strata server that is `/props`;
  `/health` returns early and is not enough. Set `identity_model` to the model name
  the engine answers (the server may rewrite it), and `version` to the same `/props`
  call so the recorded engine string is real.
- **GPU sampling.** Enable `gpu_sample` so each rep records peak utilization and
  peak VRAM beside the timing; it is the only way to confirm the model is actually
  on the card during the measurement.
- **Thinking off.** For a fair decode comparison, disable reasoning on the thinking
  engine (`--reasoning-budget 0` on llama.cpp); the non-thinking engine (PolyStrata)
  does not think, so the two arms are comparable.
- **Rounds.** Interleaved rounds (default 2) cancel thermal drift between arms. Use
  3 reps × 2 rounds for stable means; the per-arm spread is reported in the summary.
- **Assistant cards.** If the assistant (or any other model) shares a card with an
  arm, unload it for the run and reload it after, in the same command as the launch
  so no auto-reload races the measurement.

The Qwen4-35B-A3B engine A/B (PolyStrata vs llama.cpp, single/dual GPU) is
[documented in perf-tuning](../perf-tuning/QWEN4_35B_A3B_POLYSTRATA_2026-12-05.md).

## UI preferences

Column visibility and widths are stored in
`~/.config/perf-bench/ui-settings.json` (or the platform equivalent; override with
`PERF_BENCH_UI_SETTINGS` or `web.py --ui-settings`). Deleting the file only resets
the table layout; it does not touch run history. The file is written atomically and
is safe to back up with the rest of the user configuration.

## Logs

- The CLI prints to stdout and stderr, and an exit code.
- The TUI keeps events on screen; the plain renderer can be redirected when used
  non-interactively.
- The web server writes one structured line per request to stdout and per job event
  to an in-memory buffer. Set `PYTHONUNBUFFERED=1` for service managers.
- Per-run event journals live under `results/.job-<id>.jsonl` and are the durable
  record for a job that crashed or was cancelled.
- No log line contains an API key. Literal keys are redacted before formatting.

Log rotation is the responsibility of the service manager or the operator. The
server does not rotate the results directory.

## Results layout

```
results/
├── run-20261129-131545.json       # canonical run record, schema_version
├── runs.csv                       # derived append-only export
├── .job-<id>.jsonl                # in-flight / recovered journal
├── summary.md                     # generated summary
├── fusion-decode-sweep/
│   ├── run-20261129-131545.json   # nested roots are first-class history
│   └── runs.csv
└── hip-nodraft/
    └── ...
```

- `run-*.json` is canonical. `runs.csv` is a derived convenience export and may be
  rebuilt from JSON.
- History is discovered recursively under every configured results root, so nested
  experiment directories are preserved and visible in the web interface.
- A run id is unique. Existing ids are never rewritten. A new run in the same second
  receives a suffix.
- Hidden files, temporary files, journals and symlinks outside the root are not
  served or indexed as runs.

## Backup

The results directory is the only durable state. Back it up as files:

```bash
tar -czf perf-bench-results-$(date +%Y%m%d).tar.gz results/
```

- Stop the server or accept that a run in progress is journaled and will finalize on
  restart.
- Include the configuration, presets and test suites if they are not in version
  control.
- Keep the original run files; do not export from the UI as the only backup.
- A/B specs may contain hostnames and commands; store them with the same care as the
  configuration.

## Restore

1. Stop the server.
2. Restore the `results/` tree and configuration files.
3. Remove stale lock files only if no server or CLI process is running.
4. Start the server. The history index is rebuilt from the run files; journals that
   were not finalized are recovered into run records with an explicit status.
5. Verify with `GET /api/health` and by opening History in the web UI.

The index cache, if present, is derived. Deleting it is always safe.

## Retention

- The tool never deletes run files automatically.
- Retention is an operator decision. Archive whole roots rather than individual
  files so a comparison stays understandable.
- Before deleting, export the markdown summary or keep the JSON. `runs.csv` alone is
  not sufficient because it lacks the full row detail and metadata.
- Suggested practice: keep the current quarter in `results/`, move older roots to an
  archive directory and add that directory as a read-only history root if old runs
  must remain visible.

## Upgrade

1. Read the release notes for a change to `schema_version` or the HTTP API version.
2. Stop the web server and any running benchmark.
3. Back up the results tree and configuration.
4. Update the code and run `make test`.
5. Start the server and open History. Legacy runs remain readable; new fields are
   additive.
6. If a migration is required, it runs as an explicit command that writes a new
   copy; it never rewrites the originals in place.

## Troubleshooting

| Symptom | Check |
|---|---|
| `benchmark_busy` | Another CLI, TUI or web run holds the benchmark lock. The message names the run id and host. Wait or stop it deliberately. |
| `history_root_unreadable` | Permissions on a configured root; the server reports the path. |
| A run is missing from History | It may have no `run-*.json` (only a CSV), be outside every configured root, or be malformed. `GET /api/health` reports skipped files. |
| A run shows `partial` or `cancelled` | The journal was recovered after a crash or an explicit cancel. Rows up to the last journal entry are preserved. |
| Models list is empty | The target has no `/v1/models` or is unreachable. Type the model id manually and check `/health` support. |
| GPU metrics are empty | The probe runs on the server host, not on a remote target. Use a local target or a probe on the target machine. |
| Port already in use | Choose another `--port`; the server does not silently pick one. |
| Browser cannot reach the API | The server binds loopback by default. For a remote host, use SSH port forwarding; `--allow-remote` is for a trusted network only. |
| TUI is garbled on Windows | Set `PERF_BENCH_TUI=plain` or use Windows Terminal with the ANSI renderer. |
| A/B job will not cancel | Cancellation sends teardown and kills the recorded process group; a spec without teardown is flagged before the run starts. Check the journal for the last action. |

## Security posture

- No authentication by design. Loopback bind by default; remote binding is opt-in
  and warned about.
- A served page receives a per-process request token; mutations require it, a JSON
  content type and a same-origin `Origin` or `Sec-Fetch-Site`.
- A/B specs execute shell templates. They are selected from a whitelist and never
  accepted inline from the browser.
- API keys are preferably read from environment variables. Literal keys require an
  explicit flag, are not persisted and are redacted from logs.
- Static serving and history reads use real-path checks; symlinks escaping a root
  are rejected.

## Health and diagnostics

`GET /api/health` returns:

```json
{
  "status": "ok",
  "version": "0.2.0",
  "python": "3.12.3",
  "uptime_s": 3600,
  "active_jobs": 0,
  "queued_jobs": 0,
  "history_roots": [
    {"path": "/repo/results", "runs": 42, "skipped": 1, "index": "ready"}
  ],
  "last_error": null
}
```

`GET /api/diagnostics` is optional and returns the resolved configuration, capability
probe results per target and the last N server errors, with secrets removed.
