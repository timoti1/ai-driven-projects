# quality-bench

LLM quality benchmark: runs a fixed, seeded sample of well-known benchmarks
(MMLU, GSM8K, HellaSwag, ARC, MATH, Winogrande, BBH, MMLU-Pro, SuperGPQA, GPQA, AIME, HumanEval, Terminal, TerminalHard, ClassEval, Aider Polyglot) against a local model served by LM Studio, in fresh Docker
containers, and scores the results deterministically.

## Clients

| Client | Entry point | What it does |
|---|---|---|
| Command line | `run.sh`, `score.py`, `verify.py`, `compare.py`, `report.py`, `clean.py`, `prepare*.py` | Scriptable, operator runbook |
| Web UI and backend | `web.py` | The same actions in the browser: run, watch, score, compare, report, clean |

The web client is stdlib-only (no npm, no database) and calls the same scripts over
the same files, so both clients produce identical artifacts. The plan, the API
contract, the interface specification and the parity matrix are in
[docs/](docs/README.md).

## Layout

| Path | Contents |
|------|----------|
| `questions/` | blind questions per benchmark (no answers) — inputs to the containers |
| `truth/` | ground-truth answers per benchmark — host-only, never mounted into containers |
| `terminal_sandboxes/` | clean terminal task sandboxes (50 tasks) |
| `terminal_sandboxes_hard/` | clean hard terminal task sandboxes (50 tasks) |
| `code_tasks/` | code-task starters for ClassEval (86 class-level Python tasks) and Aider Polyglot (104 Python/JS/C++/Java tasks) |
| `truth/code_tests/` | hidden test files for Polyglot (never mounted into the model container) |
| `runs/` | per-run artifacts: `runs/<MODEL>_<RUN_ID>/` (answers, solutions, terminal outputs, event logs) |
| `results/` | `results_<RUN_NAME>.json` — per-benchmark scores + time |
| `meta/` | `meta_<RUN_NAME>.json` — run metadata (notes, context size, auto-resolved model file, compactions — recorded automatically by run.sh) |
| `bin/` | container helper scripts (`_show_batch.py`, `_append_batch.py`, `_time.py`, `_progress.py`) |
| `.stage/` | transient per-run staging (deleted on full success) |
| `.benchenv/` | Python venv for the host-side scripts |

## Files

- `prepare.py`, `download.py` — Phase 1: build the fixed question/truth samples (seed=1234)
- `prepare_terminal.py`, `prepare_terminal_hard.py` — Phase 1: generate terminal task sandboxes
- `prepare_classeval.py`, `prepare_polyglot.py` — Phase 1: build the ClassEval (86) and Aider Polyglot (104) code-task samples + hidden tests
- `prepare_extra.py` — build the four harder replacement benchmarks and trim the four 200-item text benches to 100
- `codebench.py` — host-side hidden-test graders for ClassEval and Polyglot
- `bin/_model_params.py` — Phase 2 helper (runs on the llama-swap host): parses the
  model's launch parameters (KV cache, draft/MTP, reasoning effort/budget, sampling,
  batch, engine) from `config.yml`; `run.sh` stores them in `meta_<RUN>.json` (`params`)
- `run.sh` — Phase 2: launch a fresh Docker container per benchmark against LM Studio
- `score.py` — Phase 3: score a run against the truth, write `results/`
- `verify.py` — host-side quick check of answer completeness
- `compare.py`, `report.py` — aggregate all runs into comparison tables
- `clean.py` — wipe runs (archive or purge) to start the table from scratch
- `Dockerfile`, `INSTRUCTIONS.md` — container image + the model's task brief
- `SCORING.md` — operator runbook (phases, steps, scoring rules)
- `webapp/`, `web.py` — web backend (store, jobs, HTTP server) and its static frontend
- `docs/` — architecture, web API, web UI, CLI/web parity
- `quality-bench.example.json` — template for the endpoint defaults

## Quick start

```bash
# 1. build the fixed samples (once)
./.benchenv/bin/python prepare.py
./.benchenv/bin/python prepare_terminal.py
./.benchenv/bin/python prepare_terminal_hard.py

# 2. run a model (default: LM Studio at 192.168.1.104:8080)
./run.sh <MODEL> [RUN_ID] [NOTE] [SEED]
# optional SEED (or BENCH_SEED env) pins generation sampling for reproducible runs

# remote / hosted models (OpenRouter, OpenAI, any OpenAI-compatible endpoint):
export OPENROUTER_API_KEY=sk-or-...
BENCH_HOST=openrouter.ai BENCH_PORT=443 BENCH_SCHEME=https BENCH_PATH_PREFIX=/api \
  BENCH_API_KEY_ENV=OPENROUTER_API_KEY BENCH_API=openai-completions \
  ./run.sh nvidia/nemotron-3.5-super-vl:free [RUN_ID] [NOTE] [SEED]

# env var reference:
#   BENCH_HOST / BENCH_PORT / BENCH_SCHEME   -> endpoint (default: 192.168.1.104:8080 http)
#   BENCH_PATH_PREFIX                       -> URL prefix before /v1/... (OpenRouter: /api)
#   BENCH_API_KEY_ENV                       -> env var name holding the API key
#   BENCH_API_KEY                           -> literal key fallback (less secure)
#   BENCH_API                               -> pi agent api value (default: openai-completions)
#   BENCH_CTX                               -> context window override (auto-detected for llama-swap)
#   BENCH_SKIP_FILE_LOOKUP=1                -> skip GGUF file resolution (needed for remote endpoints)
#   LMSTUDIO_HOST / LMSTUDIO_PORT / LMSTUDIO_KEY   -> legacy aliases for BENCH_HOST/PORT/KEY

# Loop/timeout handling:
#   bin/_progress.py watches the pi event stream inside each container and kills
#   a container when a turn loops (repeated tool/text, or repeating hidden
#   thinking). The blocked question gets a timeout (wrong) placeholder and the
#   bench relaunches for the remaining questions. Check pi_stream_<bench>.jsonl.

# 3. score + compare
./.benchenv/bin/python score.py <RUN_NAME>
./.benchenv/bin/python compare.py
python3 report.py

# 4. or do all of it in the browser (same files, same numbers)
python3 web.py                 # web UI and API on 127.0.0.1:8766
python3 web.py --no-browser --port 8766 --bench-host 192.168.1.104
make test                      # web backend tests
```

Endpoint defaults for the web form live in `quality-bench.json` (copy
`quality-bench.example.json`): CLI flags > config file > built-in defaults, the same
resolution order as `perf-bench`.

See `SCORING.md` for the full operator workflow and `INSTRUCTIONS.md` for what
the model is told inside the container, and [docs/parity.md](docs/parity.md) for the
command-line ⇄ web mapping of every action.
