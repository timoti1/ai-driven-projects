# perf-bench clients: plan and documentation

This directory holds the design and delivery plan for turning `perf-bench` from a
single command-line script into a harness with three clients that expose the same
capabilities:

| Client | Entry point | Purpose |
|---|---|---|
| Command-line | `bench.py`, `ab.py`, `hammer.py`, `summarize.py` | Scriptable, CI-friendly, existing behavior preserved |
| Terminal UI | `tui.py` | Interactive run, watch and history browsing without a browser |
| Web UI | `web.py` + static frontend | Full graphical run builder, live progress, history, comparison |

The web client is a full-stack addition: a dependency-free Python backend reads the
same files as the CLI and serves a static frontend in the visual language of the
`ai-tutor` project. There is no authorization layer and no database in this scope;
the filesystem is the storage.

## Documents

| Document | What it answers |
|---|---|
| [architecture.md](architecture.md) | What exists today, what moves, what is new, how the clients stay identical |
| [functional-spec.md](functional-spec.md) | Every option, default, resolution rule and user flow, in one parity matrix |
| [web-api.md](web-api.md) | HTTP endpoints, request and response bodies, streaming, errors, security limits |
| [web-ui.md](web-ui.md) | Screens, components, states, design tokens, accessibility |
| [tui.md](tui.md) | Terminal screens, key bindings, renderer fallbacks |
| [test-plan.md](test-plan.md) | Characterization of the old CLI, new tests, parity enforcement, acceptance criteria |
| [implementation-plan.md](implementation-plan.md) | Ordered work packages, deliverables, definition of done, risks |
| [qa-review.md](qa-review.md) | Critical self-review, findings, additional requirements, build-readiness checklist |
| [operations.md](operations.md) | Install, run, service, backup, restore, retention, upgrade, troubleshooting |
| [implementation-status.md](implementation-status.md) | What is implemented, what is verified, deliberate gaps |

## Decisions at a glance

1. **One option registry, three renderers.** A single Python registry describes
   every benchmark option, its type, default and help text. The CLI parser, the web
   JSON schema and the TUI forms are generated from it, so an option cannot exist in
   one client and be missing in another.
2. **One execution core.** Parsing, plan resolution and execution are separated.
   `bench.py` currently mixes all three; the refactor extracts them into
   `perfbench/plan.py` and `perfbench/runner.py`.
3. **The web backend is stdlib-only.** `http.server.ThreadingHTTPServer`, `json`,
   `threading`, `queue` and `urllib`. No FastAPI, no Flask, no build toolchain.
   Portability is a stated property of this project and is kept.
4. **The frontend is static HTML, CSS and ES modules.** No npm, no bundler. It
   reuses the visual language of `ai-tutor` (tokens, typography, cards, sidebar,
   badges) but not its code.
5. **Long benchmarks are asynchronous jobs.** `POST /api/runs` returns a job id;
   progress is streamed with server-sent events and the final artifact is the same
   `results/run-<id>.json` plus the appended `results/runs.csv` that the CLI writes.
6. **One benchmark at a time, across all clients.** Concurrent measurements
   contaminate each other, so a shared lock covers the CLI, TUI and web server, not
   only the web queue.
7. **History is preserved, not migrated.** Existing and nested result directories
   are read-only inputs; new run ids cannot overwrite old files; writes are atomic
   and locked across processes.
8. **Defaults are executable specification.** The canonical defaults live in
   `perfbench/options.py`; tests assert that the CLI, the web form and the TUI all
   resolve to the same plan for the same input.
9. **Backward compatibility is a test, not a promise.** Before refactoring, the
   current CLI behavior (help text, dry-run JSON, exit codes, CSV header, summarize
   output) is captured as golden fixtures.

## Scope

In scope:

- interactive and graphical clients for the existing benchmark, A/B, contention and
  load-generation capabilities;
- live model discovery from a llama-swap or llama.cpp server (`GET /v1/models`);
- run history, run detail, metric pivots, comparison and export;
- tests for both preserved and new behavior.

Out of scope for this delivery:

- authentication, users and roles;
- a database or a migration away from JSON/CSV files;
- remote multi-user scheduling;
- changing the measurement methodology or the result schema.
