# Architecture

## Layout

| Path | Contents |
|---|---|
| `web.py` | entry point: binds the server, opens the browser |
| `webapp/store.py` | filesystem API: benches, runs, results, meta, archive, comparison, report |
| `webapp/jobs.py` | job lifecycle, log streaming, bench progress parsing, exclusive run lock |
| `webapp/server.py` | `App` (config, defaults, command building) and `Handler` (HTTP + static) |
| `webapp/config.py` | config file search, defaults, UI preferences |
| `webapp/static/` | `index.html`, `styles.css` (same tokens as perf-bench), `js/app.js`, `js/table.js`, `js/format.js`, `js/charts.js` (SVG bar/line charts for the dashboard) |
| `tests/python/test_webapp.py` | store, config, jobs and HTTP tests |
| `tests/python/test_frontend.py` | frontend contract: options, routes, design tokens |
| `tests/js/smoke.mjs` | runtime smoke test: boots the real `app.js` against a DOM stub and renders every route |

## How the clients stay identical

- **Same files.** Nothing new is written by the web client: a web run writes
  `runs/<RUN_NAME>/`, `meta/meta_<RUN_NAME>.json` and (after scoring)
  `results/results_<RUN_NAME>.json`, exactly as the CLI does.
- **Same code.** `store.py` imports `compare` (llama-swap config names, model
  aliases, context/time formatting) and `score` (LaTeX-aware MATH equivalence,
  `load_time`), so a score shown in the browser equals `score.py` output and a
  comparison row equals `compare.py` output. `POST /api/compare` and `/api/report`
  additionally return the raw CLI stdout for side-by-side checking.
- **Same options.** Every `run.sh` argument and environment variable is a field of
  the Run form; `POST /api/plan` echoes the resolved command and environment before
  anything starts, which is the web equivalent of reading the command you typed.
- **Same conventions.** Run name = `<MODEL>_<RUN_ID>` with `/` and `:` replaced by
  `-`, timestamp RUN_ID by default, `RESUME=1` reusing the newest run — resolved in
  `store.resolve_run`, mirroring the shell logic.

## Execution flow

```
browser form -> POST /api/runs -> App.run_command/run_env -> jobs.JobManager.start
   -> subprocess run.sh (own process group) -> stdout lines -> SSE events
        log        : every output line
        progress   : "=== [i/N] bench=<key>" parsed into {bench, index, total}
        questions  : polled from the run dir every 2 s -> overall and current-bench counts
   -> the page also polls GET /api/runs/<RUN>/progress itself, and attaches to a run
      with no tracked job via GET /api/active (run.sh process scan)
   -> run.sh writes its whole output straight to runs/<RUN_NAME>/run.log and only
      mirrors it to stdout best-effort (a closed pipe — e.g. a web.py restart — can
      no longer kill the run with SIGPIPE); older runs without it fall back to the
      rendered pi event stream
   -> run.sh also parses the model's llama-swap entry (bin/_model_params.py) into
      meta_<RUN>.json `params`: kv cache, draft/MTP, reasoning effort/budget, sampling
   -> the run queue persists in .run-queue.json (webapp/runqueue.py): items keep
      their state (queued/running/done/failed); POST /api/queue/start arms it and a
      2 s worker thread (start_queue_worker in web.py) starts queued items as one job
      (each step followed by score.py) whenever no job or CLI run.sh is executing
        status     : running
        done       : completed | failed | cancelled (+ returncode, error)
```

Cancel is valid only while the job is queued/running; it sends `SIGTERM` to the process group, so the `docker run` pipeline dies with
the job. `run.sh` keeps `.stage/<RUN_NAME>` on an incomplete run, which is what
`RESUME=1` continues from.

## Concurrency

- `jobs.JobManager` accepts one active job (a second start raises `bench_busy`).
- `jobs.acquire_lock` writes `.quality-bench.lock` with the owner, pid and host; a
  stale lock (dead pid on the same host, or older than 6 hours) is taken over.
- The run lock is only held by `run` jobs: scoring, verify, clean and prepare run
  without it, since they touch a single run directory.

## Failure handling

Any exception in a request becomes a JSON error with a code
(`invalid_request`, `not_found`, `bench_busy`, `too_many_streams`, `server_error`)
and the last 20 errors are kept for `GET /api/diagnostics`. A failing subprocess is
a `failed` job with `exit_code` in its error, and the log already contains its output.