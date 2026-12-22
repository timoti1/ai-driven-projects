# Web API

Base URL `http://127.0.0.1:8766/`. Trust boundary: loopback host only, same-origin
`Origin`/`Sec-Fetch-Site`, and mutating requests must send `X-Quality-Bench-Token`
(the token is injected into `index.html` as `<meta name="qb-token">`, also readable
from `GET /api/session`). `--allow-remote` lifts the loopback restriction.

Errors are `{"error": {"code", "message", "details"}}` with 400 / 403 / 404 / 405 /
409 / 429 / 500.

## Reads

| Endpoint | Returns |
|---|---|
| `GET /api/health` | status, version, python, run and scored counts, active jobs, last error |
| `GET /api/session` | the request token |
| `GET /api/config` | resolved config values, defaults, config path, roots, model aliases, llama-swap model keys, which key env vars are set |
| `PUT /api/config` | `{"values": {...}}` — keys must be known defaults; written atomically to `quality-bench.json` |
| `GET /api/benches` | the ten benches: key, label, short label, question/truth counts, kind |
| `GET|POST /api/models` | endpoint fields (`scheme`, `host`, `port`, `path_prefix`, `api_key_env`, `api_key`) → `{target, models: [{id, context_length}]}` |
| `GET /api/runs` | run list; filters `q`, `status` (complete/partial/raw), `model`, `scored`. Each entry carries `active` (a `run.sh` for this run is executing right now) and `params`: the model launch parameters recorded at run start (`engine`, `ctx`, `kv`, `draft_kv`, `spec`, `draft_tokens`, `draft_model`, `mtp`, `reasoning_effort`, `reasoning_budget`, `reasoning_preserve`, sampling, batch/parallel/flash-attn/device, …) |
| `GET /api/active` | `{run, recent, job, pending, busy}`: the run executing on this host (`run.sh` in `/proc`, benches from its environment), the tracked job (`{job_id, mode, run_name, status, queue}`) if this server owns one, `pending` = persistent-queue items in state `queued`, and `busy` = run or job present (drives the disabled state of job-starting buttons); when idle, `recent` is the newest partial run modified in the last 2 hours (`model`, `run_id`, `seed`, `resume: true`) |
| `GET /api/runs/<RUN>/progress` | question progress snapshot computed from the run directory: `{overall, current, index, of, status, active, benches}`; `current` is null when the run is not executing |
| `GET /api/runs/<RUN>/log` | run output for the live pane and history: `{source, lines}`; `source` is `run.log` (written by `run.sh`), `pi_stream_<bench>.jsonl` (rendered with the same rules as `bin/_progress.py`) or `none`; `?bench=`, `?limit=` (≤5000) |
| `GET /api/runs/<RUN>` | run detail: per-bench answered/total, results, meta, manifest, times, loops, files, `params`, `active` (a `run.sh` for this run is executing) and `resume` = `{model, run_id, seed, ctx, benches, resumable}` from `run_meta.json` — what the Resume buttons send back to `POST /api/runs` (including the recorded context size so the run target guard accepts the resume) |
| `GET /api/runs/<RUN>/questions/<BENCH>` | questions with the recorded answer, truth and per-question correctness; `limit` (≤1000), `offset`, `missing=1` |
| `GET /api/runs/<RUN>/answers/<BENCH>` | raw answers JSON, `solutions.py` or the terminal `out.txt` outputs |
| `GET /api/runs/<RUN>/export` | the same detail as a downloadable JSON |
| `GET /api/compare` | one row per scored run: `config`, per-benchmark `acc`/`correct`/`total`/`time_s`, overall, time, ctx, compactions, seed, note |
| `POST /api/compare` | `{text}` — the stdout of `compare.py` |
| `GET /api/dashboard` | chart data: `candidates` (runs with a score or some answers) and, with `?runs=a,b`, `runs`: config label, overall accuracy, per-bench `{correct, total, acc, source}` (`source` = `results` or `answers` for partial runs) |
| `GET /api/runs/<RUN>/curve` | cumulative accuracy curve: `points` = `[[answered, acc_percent], …]` in sample order, `benches` = `[{bench, label, short, start, end, answered, total, correct, acc, pending?}]`, `answered` (includes completed code-task `.done` markers), `graded_answered`, `correct`, `pending`, `overall_acc` (over graded answers), `excluded: ["humaneval"]`, `pending_benches: ["classeval", "polyglot"]`. ClassEval/Polyglot get progress points when `.done` appears and keep the last graded accuracy until `score.py` runs. Cache stamp includes answer files, terminal outputs and code-task `.done` markers |
| `POST /api/report` | `{text}` — the stdout of `report.py` |
| `GET /api/archive` | runs currently in `.prev_runs/` |
| `GET /api/jobs`, `GET /api/jobs/<ID>` | job list / one job (status, command, progress, returncode, result) |
| `GET /api/jobs/<ID>/events` | server-sent events (see below) |
| `GET /api/ui-settings`, `POST /api/ui-settings` | column visibility, widths, user column order (`columnOrder`), sort, page size, last run form (secrets excluded) |
| `GET /api/diagnostics` | recent errors, jobs, interpreter, root |

## Writes

| Endpoint | Body | Effect |
|---|---|---|
| `POST /api/plan` | run form fields | resolved `command`, `run_name`, public env vars, endpoint probe (model found, context length) — nothing starts |
| `POST /api/runs` | run form fields | `202` + job; starts `bash run.sh MODEL RUN_ID NOTE SEED` with the mapped environment; the same call with `{model, run_id, resume: true}` is what the **Resume run** button sends |
| `POST /api/score` | `{run_name}` or `{model}` | `202` + job; `score.py <RUN>`; a bare model name resolves to its newest run, as in the CLI |
| `POST /api/verify` | `{run_name}` | `202` + job; `verify.py <RUN>` |
| `POST /api/clean` | `{runs: [...], all?, purge?}` | `202` + job; `clean.py <RUNS> --yes [--purge]` |
| `POST /api/restore` | `{run_name}` | moves an archived run back to `runs/` (+ its results and meta) |
| `POST /api/prepare/<script>` | `{}` | `202` + job for `prepare.py`, `prepare_terminal.py`, `prepare_terminal_hard.py`, `prepare_classeval.py`, `prepare_polyglot.py`, `download.py` |
| `POST /api/jobs/<ID>/cancel` | `{}` | `SIGTERM` to the job's process group while it is queued/running; a finished job returns `409 job_not_running` |
| `GET /api/queue` | — | the persistent run queue (`quality-bench/.run-queue.json`): `{active, items: [{id, model, note, run_id, benches, seed, state, run_name, overall_acc, error, created, started, finished}]}`; the stored request (may carry an API key) is never returned |
| `POST /api/queue/add` | `{run: runForm}` | appends a queued item (`state: queued`) and returns `{item, active, items}` |
| `POST /api/queue/remove` | `{id}` | removes a queued/done/failed item (a `running` item is refused) |
| `POST /api/queue/clear` | `{}` | drops all items except a running one and disarms the queue |
| `POST /api/queue/start` | `{}` | arms the queue and, when idle, starts all `queued` items as one job (`started: true` + job, each run followed by `score.py`); while another job or a CLI `run.sh` is running returns `{started: false, armed: true, items}` and the worker starts the batch as soon as the bench is free |
| `POST /api/queue/cancel` | `{}` | disarms the queue, cancels the active job or stops a CLI `run.sh`, and keeps remaining `queued` items for a later resume; returns `{cancelled, active: false, items}` |
| `POST /api/queue/reorder` | `{id, direction: "up"\|"down"}` | moves a `queued` item past its nearest queued neighbour and reorders pending steps of the active queue job; returns the updated queue state |

## Run form fields

| Field | run.sh mapping |
|---|---|
| `model` | `MODEL` argument (required) |
| `run_id` | `RUN_ID` argument (empty = timestamp) |
| `note` | `NOTE` argument → `meta_<RUN>.json` |
| `seed` | `SEED` argument and `BENCH_SEED` (empty = random sampling) |
| `host`, `port`, `scheme`, `path_prefix` | `BENCH_HOST/PORT/SCHEME/PATH_PREFIX` |
| `api_key_env`, `api_key`, `api`, `provider` | `BENCH_API_KEY_ENV`, `BENCH_API_KEY`, `BENCH_API`, `BENCH_PROVIDER` |
| `ctx` | `BENCH_CTX` (empty = auto-detected from the server) |
| `temperature`, `retries` | `BENCH_TEMPERATURE`, `BENCH_RETRIES` |
| `benches` | `BENCH_ORDER` (unset = all ten) |
| `resume` | `RESUME=1` |
| `ssh_target`, `ssh_pass`, `skip_file_lookup` | `BENCH_SSH_TARGET`, `BENCH_SSH_PASS`, `BENCH_SKIP_FILE_LOOKUP` |

## SSE events

| Event | Payload |
|---|---|
| `log` | `{message}` — every stdout line of the command |
| `progress` | `{bench, index, total, label, run_name}` — the current bench group |
| `questions` | `{overall: {answered, total, percent}, current: {bench, label, answered, total}\|null, index, of}` — emitted at start, whenever a poll of the run directory sees new answers (every 2 s), and once more when the job ends; `total` is the sum of the selected benches' question counts |
| `status` | `{status, run_name, mode, queue}` |
| `step` | `{run_name, index, total, queue}` — the queue moved on to this run (same job, same SSE stream) |
| `done` | `{status, run_name, returncode, result, error, queue}`; `result = {runs: [{run_name, returncode}, …]}` for a multi-run queue job |
| `error` | `{code, message, details}` |

The curve and the per-bench scores are derived from the recorded answers with the same
scorers as `score.py` (LaTeX-aware MATH, numeric GSM8K/Terminal, string match for the
choice benches, `norm_str` for BBH); `results_<RUN>.json` wins when it exists, so a
scored run shows the official numbers and a partial run still gets a curve up to its
answered questions. HumanEval is excluded from the curve: its per-question result needs
running the submitted code.

`questions` counts come from the same files `run.sh` uses: `answers.json` entries per
text bench, `def ` lines in `solutions.py` for HumanEval, `*.txt` outputs per terminal
bench, and `.done` markers under `tasks/<id>/` for ClassEval/Polyglot code tasks. The current bench is the one whose `pi_stream_<bench>.jsonl` was written last,
moving on to the next incomplete bench between containers. `GET /api/jobs/<ID>` carries
the latest snapshot as `questions`, and `GET /api/runs/<RUN>/progress` returns the same
shape for any run, whether or not a job is tracked (so a browser refresh after a server
restart, or a run started from the CLI, still shows live progress).

Reconnect with `Last-Event-ID`; the last 4000 events are replayed, so a refresh
restores the full log and progress.

## Static

`/` serves `webapp/static/index.html`; unknown paths are 404; anything outside the
static directory is refused. Content-Security-Policy allows only self-hosted styles,
scripts and fonts, so the UI works offline with the system font stack.