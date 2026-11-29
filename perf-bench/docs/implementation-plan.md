# Implementation plan

Work is ordered so that the existing command line is protected first, then the
shared core is extracted, then the clients are added. Each stage leaves the
repository in a working state and has its own definition of done. Estimates assume
one developer familiar with the codebase and are given in working days.

## Stage 1: baseline and characterization

**Goal:** lock the current behavior before touching structure.

Tasks:

1. Add `tests/python/` with the characterization tests from
   [test-plan.md](test-plan.md) that run today's `bench.py`, `ab.py`, `hammer.py`
   and `summarize.py` through subprocesses.
2. Record golden fixtures: usage text, list output, dry-run plans for several flag
   combinations, CSV header, run JSON shape, summarize markdown, A/B aggregate.
3. Add a tiny fake inference server fixture for later use; no test depends on it
   yet.
4. Add a `Makefile` with `test`, `check` and placeholders for `web`, `tui`.
5. Add `docs/` to the repository and link it from `README.md`.

Deliverables: passing test suite against the unmodified code, golden fixtures,
`Makefile`, documentation index.

Definition of done: `make test` passes on Linux and on Windows with `py`; a
deliberate change to any captured output makes a test fail.

Estimate: 2 days.

## Stage 2: core extraction

**Goal:** separate options, configuration, planning and execution without changing
observable behavior.

Tasks:

1. Create `perfbench/options.py` with the registry and canonical defaults.
2. Create `perfbench/config.py`, moving the config search and preset resolution out
   of `bench.py`.
3. Create `perfbench/plan.py` with `RunRequest`, `ResolvedTarget`, `RunPlan` and
   validation. It returns structured errors instead of calling `sys.exit`.
4. Create `perfbench/runner.py` with `execute(plan, reporter)`; move the target and
   suite loops out of `bench.py`. Add cancellation checks between suites, cases and
   repetitions.
5. Create `perfbench/results.py` from `lib/report.py` plus a new reader; keep
   `FIELDS` and the on-disk format. Add atomic writes, a writer lock and unique run
   ids.
6. Create `perfbench/history.py` with recursive multi-root discovery, a rebuildable
   index and a legacy adapter.
7. Create `perfbench/locking.py` with the cross-process benchmark lock and the
   writer lock.
8. Create `perfbench/summary.py` from `summarize.py` pivot logic; make the CLI a
   renderer over it.
9. Create `perfbench/reporting.py` with `Reporter` and a `ConsoleReporter`.
10. Create `perfbench/journal.py` with the append-only row journal and recovery.
11. Move `engine.py`, `prompt.py`, `ab.py`, `util.py` into `perfbench/`; leave
    `lib/*.py` shims that re-export.
12. Rewrite `bench.py`, `ab.py`, `hammer.py`, `summarize.py` as thin entry points.
13. Extend run JSON with optional `schema_version`, `status`, timestamps and `meta`;
    write them from the runner, not from every client.

Deliverables: core package, compatibility shims, unchanged CLI output, atomic
persistence, history reader, cross-process locks.

Definition of done: all characterization tests pass unchanged; `--dry-run` output
is byte-identical for the captured cases; `results/runs.csv` is unchanged; a
simulated crash leaves the previous run file intact; nested roots are discovered.

Estimate: 4 days.

## Stage 3: job execution and event streaming

**Goal:** a run that can be started, watched and cancelled without blocking an HTTP
request.

Tasks:

1. `perfbench/jobs.py`: job record, state machine, bounded event buffer with
   sequence numbers, single benchmark slot, queue policy and cross-client lock
   integration.
2. Reporter implementation that emits `log`, `row`, `progress`, `status`, `done` and
   `error` events into the job buffer.
3. Cooperative cancellation through `threading.Event`, checked in the runner and in
   the load generator loop; process-group teardown for A/B children.
4. Journaling and crash-safe finalization: append rows to `.job-<id>.jsonl`, write
   run JSON atomically and CSV under a writer lock, and recover orphaned journals on
   startup as `partial` runs.
5. SSE subscriber queues, slow-consumer disconnect, client limits and socket idle
   timeouts.
6. Tests for lifecycle, buffering, replay, recovery, cross-client lock and
   cancellation.

Deliverables: job manager, journal, recovery, reporter events, tests.

Definition of done: a fake long run can be started in a worker thread, observed via
events, cancelled, and leaves consistent files; a crash is recovered as `partial`;
a second benchmark across any client returns `benchmark_busy` or queues according to
configuration.

Estimate: 2 days.

## Stage 4: web backend

**Goal:** expose the core over HTTP and serve the frontend.

Tasks:

1. `perfbench/clients/web/server.py`: `ThreadingHTTPServer`, routing table, JSON
   helpers, body and query limits, static file serving with real-path protection,
   Host/Origin/token checks, socket timeouts, graceful shutdown, `--config`,
   `--profile-dir`, `--host`, `--port`, `--results-root`, `--queue-depth`,
   `--max-sse-clients`, `--allow-remote`, `--allow-literal-key`, `--no-browser`.
2. `perfbench/clients/web/api.py`: all endpoints from [web-api.md](web-api.md),
   using only the core.
3. SSE endpoint with `Last-Event-ID` replay, keep-alive comments, per-subscriber
   backpressure and buffer reset.
4. `perfbench/models.py` and the models endpoint, with environment-key resolution,
   capability probes and structured errors.
5. History endpoints over all configured roots, including nested directories, legacy
   files, partial runs, warnings and pagination.
6. Summary endpoints reusing `perfbench/summary.py` and returning comparability
   warnings.
7. A/B and hammer endpoints; spec whitelist; no inline shell content; child-process
   teardown on cancel.
8. Profiles, roots, diagnostics, health and request logging with secret redaction.
9. `web.py` entry point; `pb-web` launcher in `install.sh`/`install.ps1`.
10. Backend tests through real HTTP on an ephemeral port.

Deliverables: working API and test coverage.

Definition of done: every endpoint has a test; `POST /api/plan` matches the CLI dry
run; a complete run can be driven from HTTP against the fake server; nested history
roots are visible; static traversal, DNS rebinding and disallowed A/B spec paths are
rejected.

Estimate: 5 days.

## Stage 5: web interface

**Goal:** a complete, usable graphical client with the same options as the CLI.

Tasks:

1. `index.html`, `styles.css`, design tokens, shell layout, router and store.
2. Run screen with target, live models, suites, run settings and the advanced
   panel.
3. Plan preview, running state, SSE log, rows table, cancel and result card.
4. History, run detail, pivot, export and charts.
5. Compare screen with markdown save.
6. A/B, load, targets and suites screens.
7. Accessibility pass: labels, focus, keyboard paths, ARIA live regions, contrast.
8. Responsive pass and print styles.
9. Frontend pure-function tests and the static HTML contract test.

Deliverables: static frontend, no build step.

Definition of done: the manual acceptance checklist passes; the form's initial
state matches the CLI defaults; every option from the parity matrix is present in
the UI; the page works with the server bound to loopback and no network access
beyond it.

Estimate: 6 days.

## Stage 6: terminal UI

**Goal:** interactive terminal client with the same capabilities.

Tasks:

1. `perfbench/clients/tui/` state machine and effects, independent of the renderer.
2. `plain` renderer first, because it is testable and works everywhere.
3. `curses` renderer for POSIX and WSL.
4. `ansi` renderer with `msvcrt` input for native Windows.
5. Screens: Run, History, Detail, Compare, A/B, Load, Targets, Suites, Settings.
6. Live log, progress, cancel and retry.
7. `tui.py` entry point and `pb-tui` launcher.
8. State machine and renderer tests.

Deliverables: TUI entry point and tests.

Definition of done: a full benchmark can be configured, previewed, run, watched,
cancelled and inspected without the CLI; `plain` mode works when piped; the same
plan is produced as the CLI for the same choices.

Estimate: 4 days.

## Stage 7: hardening and release

**Goal:** close gaps found by review and prove the compatibility contract.

Tasks:

1. Run the full test suite on Linux, WSL and Windows with Python 3.9 and 3.12.
2. Run the manual acceptance checklist against a real llama-swap target.
3. Verify the real `results/` tree, including nested `fusion-*` roots, appears
   correctly and is byte-identical before and after indexing and export.
4. Run crash, cancel, restart and concurrent-writer recovery drills; confirm every
   recovered run has an explicit status.
5. Review security: loopback default, Host/Origin/token checks, redaction,
   traversal, symlink escape, spec whitelist, body and SSE limits.
6. Review performance: history index with 1000 runs across 10 roots, raw-row page
   size, SSE reconnect and a 24-hour soak.
7. Review [operations.md](operations.md): backup, restore, retention, service start,
   upgrade and troubleshooting.
8. Update `README.md` with the two new clients, documentation links and examples.
9. Bump the version and write release notes describing additive changes only.
10. Update `install.sh` and `install.ps1` help text.

Deliverables: release notes, updated README, green checks.

Definition of done: all acceptance criteria from
[test-plan.md](test-plan.md) are met, and no public CLI behavior has changed.

Estimate: 2 days.

## Dependency order

```
baseline -> core extraction -> jobs -> web backend -> web interface
                                   \-> terminal UI
                                                       \-> hardening
```

The web interface and the terminal UI can proceed in parallel once the backend and
the job model are stable; they share the plan and the event model but no code.

Total estimate: about 30 working days for one developer, excluding real-hardware
testing time. The increase over the first draft is the durability, locking, history
discovery and server-hardening work found in [qa-review.md](qa-review.md).

## Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Refactor changes a default or a flag | Results and scripts silently break | Characterization tests first; registry-driven parser; parity tests |
| Web UI and CLI drift over time | Two tools with different capability | Single registry, parity tests in CI, no hand-written option lists |
| A browser run blocks or loses progress | User repeats a long benchmark | Async jobs, bounded event buffer, SSE with replay, polling fallback |
| Two benchmarks run at once and contaminate numbers | Invalid results | Cross-client benchmark lock, explicit `benchmark_busy`, UI warning, load generator separate |
| Run id collision overwrites history | Lost measurements | Unique id with collision check, atomic write, test that old files stay intact |
| A crash leaves truncated result files | Unreadable history | Journal, temporary file plus `os.replace`, startup recovery, explicit `partial` status |
| Nested or multiple result roots are missed | History appears incomplete | Recursive multi-root index, root filter, test against the real `results/fusion-*` layout |
| Slow SSE client exhausts memory or threads | Server instability | Per-subscriber bounded queues, disconnect, client cap, socket timeout |
| Local API is reachable by a malicious page | Unintended runs or file reads | Host/Origin/fetch-site checks, request token, JSON content type, loopback default |
| A/B spec becomes remote command execution | Security issue | Whitelisted spec files only; no inline shell in requests; loopback default |
| API keys leak into logs or result files | Credential exposure | Environment-variable names preferred; literal keys held in memory only; redaction test |
| Large result files make the history page slow | Poor usability | Read run metadata lazily, paginate rows, cache the directory listing with mtime |
| `curses` missing on Windows | TUI unusable on a target platform | ANSI and plain renderers selected automatically |
| Path traversal through results or static paths | Local file exposure | Shared path resolver, symlink check, tests |
| Long benchmarks and browser sleep | Lost SSE connection | Reconnect with `Last-Event-ID`, fall back to polling, durable job status from files at completion |
| Scope grows into presets/suite editing | Delays the core delivery | Editing is explicitly a later increment behind `--allow-config-write` |

## Compatibility and rollout

- No breaking changes: entry points, flags, exit codes, CSV columns, run JSON keys
  and suite JSON schema are preserved.
- New entry points (`tui.py`, `web.py`) and new launchers (`pb-tui`, `pb-web`) are
  additive.
- New run JSON fields (`schema_version`, `status`, `started_at`, `finished_at`,
  `meta`) are optional and additive; old readers ignore them and old files remain
  readable. New run ids may carry a collision suffix; existing ids are unchanged.
- A journal is an additional hidden file, not a replacement for the run record.
- If a change must alter an artifact, it gets a version field and a migration note
  before it ships, not a silent rewrite.
- The web server is off by default; the CLI remains the primary interface for
  scripts and CI.

## Later increments

Not part of this delivery, listed so the design leaves room:

- presets and suite editor with `--allow-config-write`;
- scheduled or repeated benchmark profiles;
- export to a shared dashboard;
- authentication and multi-user access, if the tool moves to a shared host;
- a setup screen for llama-swap launch configurations.
