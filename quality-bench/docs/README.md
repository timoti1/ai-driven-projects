# quality-bench web client: plan and documentation

The CLI (`run.sh`, `score.py`, `verify.py`, `compare.py`, `report.py`, `clean.py`,
the `prepare*.py` scripts) stays the source of truth. The web client is a
dependency-free Python backend over the same files plus a static frontend in the
visual language of `perf-bench` / `ai-tutor`. The filesystem is the storage; there
is no database and no authentication layer.

| Document | What it answers |
|---|---|
| [architecture.md](architecture.md) | Package layout, how the CLI is reused, how the clients stay identical |
| [web-api.md](web-api.md) | HTTP endpoints, request bodies, SSE events, errors |
| [web-ui.md](web-ui.md) | Screens, components, design tokens |
| [parity.md](parity.md) | One action, two clients: the CLI command and the web path |
| [question-audit.md](question-audit.md) | Question-key and scorer audit (ambiguous/flawed items, MATH equivalence) |
| [question-revision.md](question-revision.md) | Difficulty revision: all-correct questions replaced from official sources |

## Decisions at a glance

1. **The CLI is called, not reimplemented.** A run starts `run.sh` as a subprocess
   with the same environment variables the operator sets on the command line;
   scoring, verify, clean and prepare call their scripts. `webapp/store.py` imports
   `compare`, `report` and `score` so the web shows exactly the numbers the CLI prints.
2. **Stdlib only.** `ThreadingHTTPServer`, `json`, `threading`, `urllib`. No FastAPI,
   no npm, no bundler — the tool must run on a benchmark host with no network.
3. **One run at a time.** `run.sh` mounts `runs/<RUN_NAME>` as `/work` in every
   container, so a shared lock file (`.quality-bench.lock`) guards the run, and a
   second start is rejected with `409 bench_busy`.
4. **Long operations are jobs.** `POST /api/runs`, `/api/score`, `/api/verify`,
   `/api/clean` and `/api/prepare/*` return a job id; progress and the command log
   stream over server-sent events, and a page refresh re-attaches to the running job.
5. **History is preserved.** Clean moves a run to `.prev_runs/` (restorable from the
   Tools page) and only `--purge` deletes; questions, truth and archived runs are read-only.
6. **Config precedence mirrors perf-bench:** CLI flags > `quality-bench.json` >
   defaults in `webapp/config.py`.
7. **Bench subset is a real feature:** `run.sh` gained `BENCH_ORDER=gsm8k,math`;
   the Run page chips write that variable, so a subset run is reproducible from the CLI too.

## Out of scope

- authentication, users, roles and remote multi-user scheduling;
- a database or a migration away from JSON files;
- changing the benchmark methodology, the sample or the result schema.