# CLI and web parity

Every action the operator can take from a terminal exists in the browser, on the same
files, producing the same artifacts. The right column is what the web does internally.

| Action | Command line | Web |
|---|---|---|
| Run a model | `./run.sh MODEL [RUN_ID] [NOTE] [SEED]` | Run page → Run (`POST /api/runs`) |
| Run a bench subset | `BENCH_ORDER=gsm8k,math ./run.sh MODEL` | Run page → Bench chips |
| Continue an interrupted run | `RESUME=1 ./run.sh MODEL RUN_ID` | Run page → RESUME checkbox, or the **Resume run** button on a parked partial run |
| Read the run output later | `cat runs/<RUN>/run.log` | Log pane (live) and Run detail → Run log. Resumed runs append to the same file |
| Local endpoint | `BENCH_HOST/PORT/SCHEME` | Run page → Endpoint fields |
| Hosted endpoint | `BENCH_PATH_PREFIX=/api BENCH_API_KEY_ENV=…` | Run page → Path prefix / API key env var |
| Context override | `BENCH_CTX=32768 ./run.sh …` | Run page → Context window (auto-filled from `/v1/models`) |
| Greedy sampling | `BENCH_TEMPERATURE=0 ./run.sh …` | Run page → Temperature |
| Retries | `BENCH_RETRIES=3 ./run.sh …` | Run page → Retries per bench |
| Skip GGUF lookup | `BENCH_SKIP_FILE_LOOKUP=1 ./run.sh …` | Run page → Advanced |
| Inspect the resolved command | read the shell line you are about to run | Run page → Preview (`POST /api/plan`) |
| Watch progress | console output of `run.sh` | Live log over SSE, bench progress bar |
| Cancel a run | `Ctrl-C` | Live panel → Cancel (`SIGTERM` to the process group) |
| Score a run | `score.py MODEL [RUN_ID]` or `score.py RUN_NAME` | Detail/History → Score; bare model resolves to the newest run |
| Quick completeness check | `verify.py RUN_NAME` | Tools → Verify |
| Comparison table | `compare.py` | Compare (plus a button showing `compare.py` stdout) |
| Summary report | `report.py` | Report (plus `report.py` stdout) |
| Per-question inspection | open `runs/<RUN>/answers.json`, `truth/truth_<BENCH>.json` | Detail → bench row → questions with correctness, Raw answers |
| List runs | `clean.py --list` | History table (filters, search) |
| Wipe runs | `clean.py RUN… [--purge] [--all]` | Tools → Clean (Archive / Purge) |
| Restore an archived run | `mv .prev_runs/runs/<RUN> runs/` | Tools → Archived runs → Restore |
| Build the sample | `prepare.py`, `prepare_terminal.py`, `prepare_terminal_hard.py`, `prepare_classeval.py`, `prepare_polyglot.py` | Tools → Prepare |
| Fetch model files list | `download.py` | Tools → Prepare |
| Read run metadata | `cat meta/meta_<RUN>.json` | Detail metrics + `meta` in the API payload |
| Model launch parameters (KV cache, MTP/draft, reasoning, sampling) | recorded into `meta_<RUN>.json` → `params` by `run.sh` (parsed from `~/llama-swap/config.yml` via `bin/_model_params.py`) | History columns KV / Draft KV / Spec-MTP / Reasoning / Engine, detail → Model parameters |
| See why a bench scored 0 | loop footnotes printed by `score.py`/`compare.py` | `.loop_<bench>` markers in the run detail and compare footnotes |

## Where the two clients agree by construction

- Run naming (`<MODEL>_<RUN_ID>`, `/` and `:` → `-`, timestamp default, RESUME reuse)
  is resolved in `store.resolve_run`, mirroring `run.sh`.
- Scores come from `score.py` itself; comparison and report rows reuse the
  `compare.py` / `report.py` helpers, so numbers cannot drift between clients.
- The web never writes anything the CLI would not write: `runs/`, `meta/`, `results/`
  and `.prev_runs/` only.