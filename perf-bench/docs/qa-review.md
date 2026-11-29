# QA review of the plan

This is a critical self-review of the client and web plan. It asks four questions:
is the plan complete enough to build from, will the system be reliable, is it
universal enough for the engines this harness targets, and can the existing run
history be preserved and inspected in the web interface.

## Verdict

The architecture is sound: one option registry, one execution core, thin clients,
no database, no authentication. The initial plan was **not yet build-ready**. It
described the happy path well and under-specified durability, cross-client
coordination, history discovery, server trust boundaries and operations. Those gaps
are addressed in the revised documents listed below.

Readiness after revision: ready to start implementation, with the operational items
in [operations.md](operations.md) treated as part of the delivery, not as an
afterthought.

## Findings

Severity reflects the cost if the issue reached implementation unchanged.

| Severity | Finding | Evidence | Disposition |
|---|---|---|---|
| Critical | History discovery misses nested result directories | The repository already contains `results/fusion-decode-sweep/run-20261129-131545.json`, `results/fusion-nodraft/...` and `results/hip-nodraft/...`, each with its own `runs.csv`. A top-level `results/run-*.json` scan would hide them. | History now scans multiple configured roots recursively, deduplicates by root and run id, and exposes a root filter. See [architecture.md](architecture.md) and [web-api.md](web-api.md). |
| Critical | Run id collision can overwrite history | `run_id` is `%Y%m%d-%H%M%S`; two runs inside one second write the same `run-<id>.json`. | Run ids become unique by construction, with a collision check and a suffix; existing ids are never rewritten. Test added. |
| Critical | Concurrent writers can corrupt `runs.csv` and each other's runs | The web single-slot rule does not stop a CLI or TUI run. CSV append and run JSON writes have no lock. | A cross-client advisory benchmark lock and a results writer lock are now required; the second benchmark is refused with a clear message. |
| Critical | Writes are not atomic | A crash during `json.dump` leaves a truncated `run-*.json` that the history reader must then handle. | Write to a temporary file in the same directory, flush and `fsync`, then `os.replace`; CSV appends are locked and line-buffered. Temporary files are cleaned on startup. |
| High | No journal for long, cancelled or crashed runs | A multi-hour run writes nothing until the end; cancellation or a crash loses all rows. | An append-only `results/.job-<id>.jsonl` journal is written as rows arrive. A finalizer turns it into a run record with status `completed`, `cancelled` or `partial`; recovery runs at startup. |
| High | A/B subprocesses can survive cancellation | `ab.py` launches servers and teardown is optional; an HTTP job cancel only checks an event. | Cancellation kills the recorded process group, runs teardown, and records orphan information. A/B specs must declare teardown or the job warns before starting. |
| High | SSE has no backpressure or client limits | A slow or disconnected browser can grow the event buffer or hold a thread indefinitely. | Per-subscriber bounded queues, slow-consumer disconnect, maximum SSE clients, socket timeouts and a capped event buffer are required. |
| High | Local API has no trust boundary | No authentication is a stated requirement, but a localhost API is still reachable by a malicious page or DNS rebinding. | Host header validation, `Origin` / `Sec-Fetch-Site` checks, JSON content type enforcement and a per-process request token are added. The server stays loopback-only by default. |
| High | Per-run config parity is missing | The CLI has `--config`; the initial web design only used the server startup config. | A whitelisted profile mechanism (`config` / `profile` in the request, `GET /api/profiles`) closes the gap without allowing arbitrary path reads. |
| High | History schema has no version or migration policy | New metadata fields were additive, but nothing said how readers evolve or how a future breaking change is handled. | `schema_version` in run records and CSV-adjacent metadata, a dual-reader policy and an explicit migration rule are required. |
| High | Metric semantics and comparability are not enforced in the UI | `mtp_acc` is a ratio, `health_ok` is boolean, `cache_hit_tps` is an approximation, and decode depends on depth. Comparing runs with different suites or prompt sizes is misleading. | The UI uses unit-aware columns, never plots a ratio as tok/s, and shows a comparability warning listing differing suites, depths, repeats, prompt sizes and engine builds. |
| High | Operations are absent | No backup, retention, service startup, log rotation, upgrade or recovery procedure. | [operations.md](operations.md) now covers install, run, service, backup, restore, retention, upgrade and troubleshooting. |
| Medium | Input types are inconsistent between config and CLI | `depths` may be a comma string in flags and a list in a config file; targets may be strings, dicts or presets. | The core normalizes both forms; tests cover strings, lists and structured targets. |
| Medium | Mode-specific validation is undefined | `bench.py --llama-bench` currently still requires a target, although the mode does not use one. | The first release preserves the current exit behavior and documents it; a later fix must change both clients and the golden test together. |
| Medium | External fonts break offline use | The UI specification allowed loading Google Fonts when online. | System font stack is the default; external assets are prohibited by the content security policy unless an explicit offline copy is installed. |
| Medium | Unbounded requests and responses | No limits on body size, query length, history page size, raw-row page size or concurrent jobs. | Explicit limits are defined in [web-api.md](web-api.md) and tested. |
| Medium | Windows durability is assumed, not verified | Advisory locks, `os.replace`, signals and terminal rendering differ on Windows. | Tests run on Windows; the lock module uses a platform-specific implementation with the same interface; the TUI keeps the plain renderer. |
| Medium | Literal API keys can leak through logs and proxies | `--api-key` is a documented CLI option, so parity requires it, but the web path is riskier. | Literal keys require an explicit server flag and a UI confirmation; they are never persisted and are redacted from logs. Environment variables remain the default. |
| Medium | History index performance is unproven | Hundreds of run files and large JSON documents can make a naive scan slow. | A rebuildable in-memory index with mtime/size invalidation and an optional atomic cache file is specified; performance is tested at 1000 runs. |
| Medium | Browser behaviour has no automated end-to-end test | The plan relied on a manual checklist. | Node tests cover pure logic; an optional Playwright smoke suite is specified for environments that have it, and the manual checklist remains mandatory. |
| Low | Accessibility is checked only manually | Token contrast is good but forced-colors, focus traps and table captions were not specified. | Added to the UI and test checklists. |
| Low | Time zone and clock changes are unspecified | Run ids and timestamps use local time. | Keep local time for compatibility, store an ISO timestamp with offset, and never use timestamps for ordering when a unique id exists. |
| Low | History CSV and JSON can disagree | The CSV is append-only across roots; a crashed run may exist in neither or only one. | JSON is the canonical run record; CSV is a derived, rebuildable export. The history reader uses JSON only and can rebuild a root's CSV on request. |

## Additional requirements

These are now part of the specification, not optional ideas.

### History preservation contract

- Existing files under `results/`, including nested directories and their `runs.csv`,
  are read-only inputs. The tool never rewrites, renames or deletes them.
- Every existing run remains visible. Legacy records without `meta`, `status` or
  `schema_version` are adapted in memory.
- A run is identified by `(root, run_id)`. The UI can show all roots or one root.
- New run ids are unique even within one second; the writer never overwrites an
  existing file.
- A derived history index may be cached, but it is always rebuildable from the run
  files and is never the source of truth.
- A malformed or truncated run file is skipped with a visible warning, not a failed
  page and not deletion.
- Export and backup operate on the original bytes where possible.

### Durability and cross-client coordination

- All result writes are atomic and locked across processes, not only threads.
- One benchmark may run at a time across CLI, TUI and web. The lock is advisory but
  shared by every client; the second client refuses with a message that names the
  holder.
- A long run journals rows incrementally; cancellation and crash recovery produce a
  run record with an explicit status.
- Orphaned temporary files and stale locks are cleaned at startup with a bounded
  age check; a live lock is never removed.

### Server trust boundary despite no authentication

- Loopback bind is the default; a non-loopback bind requires an explicit flag.
- Validate `Host`, `Origin` and `Sec-Fetch-Site`; reject cross-site requests.
- Require `Content-Type: application/json` for mutating endpoints.
- Issue a per-process request token to the served page and require it on mutations.
- Redact keys and authorization headers from every log line.
- Restrict filesystem reads to configured roots with real-path checks against
  symlink escape.

### Universality and engine degradation

- Never assume `/health`, `/props` or `/tokenize` exist. Each capability is probed
  once per target, cached briefly, and reported in the UI.
- A target without `/v1/models` still accepts a manually typed model id.
- A target with no server timings uses the existing wall-clock derivation and the UI
  marks the source as `derived`.
- Hosted endpoints with a path prefix and an environment key remain first-class.
- Metrics are rendered dynamically, so a new metric name appears without a frontend
  code change.
- The GPU probe is local to the machine running the server; the UI states this and
  warns when the target is remote.

### Configuration profiles

- The server discovers configuration files from a whitelisted directory (the
  repository root and an optional `--profile-dir`).
- A run request may name a profile; the resolved path is checked with `realpath`.
- The CLI keeps its unrestricted `--config` behavior.
- Arbitrary suite, spec and output paths remain CLI-only; the web deviations are
  listed explicitly in [functional-spec.md](functional-spec.md).

### Observability and operations

- Structured server logs with request id, job id, method, path, status and duration.
- `GET /api/health` reports version, uptime, active jobs, history roots and index
  state.
- Graceful shutdown stops accepting requests, cancels or detaches jobs safely and
  flushes journals.
- Backup and restore procedures, retention guidance and an upgrade procedure are
  documented in [operations.md](operations.md).

## Residual risks accepted for this delivery

- **No authentication.** The tool is for one trusted operator on a local or trusted
  network. This is a stated product constraint, not an oversight.
- **No database.** The history index is rebuilt from files; with tens of thousands
  of runs a dedicated index would be needed.
- **Browser end-to-end automation is optional.** Pure logic and the API are tested;
  the full browser flow has a manual acceptance checklist and an optional Playwright
  suite.
- **Measurement validity cannot be enforced by software.** The UI warns about
  incomparable runs and concurrent workloads, but the operator still decides what to
  quote.

## Build-readiness checklist

A checked item means the requirement is specified in this plan and has a test or
review task attached. It does not mean the code is implemented yet.

- [x] Every CLI capability has a TUI and web counterpart, or a documented deviation.
- [x] Every default has one canonical definition and a parity test.
- [x] Existing and nested run history is discoverable and read-only.
- [x] Run ids cannot overwrite history.
- [x] Result writes are atomic and locked across clients.
- [x] Long runs survive cancellation and crash with an explicit status.
- [x] Server trust boundary, request limits and SSE backpressure are specified.
- [x] Schema versioning and migration policy exist.
- [x] Operations, backup and retention are documented.
- [x] Tests exist for each critical and high finding in [test-plan.md](test-plan.md).
