# Test plan

## Goals

1. Prove that the existing command-line behavior is unchanged by the refactor.
2. Prove that the terminal UI and the web client expose the same options and the
   same defaults as the command line.
3. Prove that the new backend, job lifecycle, history reader and streaming work
   without a database, and survive malformed files.
4. Keep the test suite dependency-free and runnable on a host with no network, no
   GPU and no browser.

Non-goals: verifying model quality, validating vendor GPU drivers, load testing the
web server, or testing against a real llama-swap instance in CI.

## Harness

- Python standard library `unittest`; no pytest requirement.
- Tests live in `tests/python/` while benchmark suites remain in `tests/*.json`.
  This avoids moving the suite files and breaking user paths.
- Run:

```bash
python3 -m unittest discover -s tests/python -v
# or
make test
```

- A fake inference server is built on `http.server` and used by integration tests.
  It exposes `/health`, `/v1/models`, `/props`, `/tokenize` and
  `/v1/chat/completions`, returns deterministic `timings` and supports streaming.
  It can be configured to fail, delay or return malformed JSON.
- Temporary results directories are created with `tempfile.TemporaryDirectory`;
  tests never write into the repository `results/`.
- Time and randomness are injected where they matter: run ids, `time.monotonic`,
  and the prompt nonce. Tests assert structure and relationships, not wall-clock
  values.

## Layer 1: baseline characterization of the current CLI

This runs **before** any refactor and produces golden fixtures that lock the
current contract.

| Test | What it captures |
|---|---|
| `test_cli_no_args_prints_usage_and_exits_2` | full help text, usage note, exit code |
| `test_cli_list_tests` | output lines and order for the six built-in suites |
| `test_cli_list_targets` | preset output format |
| `test_cli_dry_run_defaults` | resolved plan with a fixed config, all keys |
| `test_cli_dry_run_flags_override_config` | flag > config > default precedence |
| `test_cli_config_search_order` | `--config`, `PERF_BENCH_CONFIG`, cwd file, XDG |
| `test_cli_repeatable_target_and_host_target` | multiple targets, host target merge |
| `test_cli_rejects_unknown_test_suite` | error message and exit code |
| `test_csv_header_matches_report_fields` | exact `runs.csv` header |
| `test_run_json_shape` | `run_id`, `tag`, `rows`, row keys |
| `test_summarize_markdown_golden` | pivot layout, `⚠`, best-value bold, footer |
| `test_ab_aggregate_and_alternation` | round order, median aggregation, deltas |
| `test_hammer_url_and_counters` | URL construction, thread count, final line |

Fixtures are stored under `tests/python/fixtures/`. A golden file may only change
with a deliberate, reviewed contract change.

The characterization tests call the existing scripts through
`subprocess.run([sys.executable, "bench.py", ...])`, so they exercise argparse and
exit codes, not internal functions. After the refactor the same tests must pass
without modification. This is the primary guarantee that the console functionality
survives.

## Layer 2: core unit tests

### Option registry and defaults

- `test_registry_names_are_unique`
- `test_cli_parser_matches_registry` — every registry option has a flag and every
  parser action is in the registry.
- `test_web_schema_matches_registry` — `GET /api/options` exposes every registry
  field with the same type and default.
- `test_tui_form_matches_registry` — the state machine's field list equals the
  registry.
- `test_default_plan_matches_cli` — plan built from defaults equals CLI dry-run.
- `test_api_initial_plan_matches_cli_default_plan` — web form initial state with the
  same config equals CLI dry-run.
- `test_unknown_api_field_rejected`

### Plan resolution and validation

- `test_target_preset_resolution`
- `test_host_port_target_resolution`
- `test_multiple_targets_preserve_order`
- `test_model_required_unless_dry_run`
- `test_depths_and_pp_sizes_parse_and_override`
- `test_custom_suite_path_loading`
- `test_out_path_inside_results_root_only` (web) and unrestricted path (CLI)
- `test_invalid_scheme_and_gpu_mode_rejected`
- `test_benchmark_mode_matrix` — bench, llama-bench, ab, probe, hammer plans.

### Results and history

- `test_run_json_round_trip`
- `test_legacy_run_json_without_meta_is_readable`
- `test_corrupt_run_json_is_skipped_with_warning`
- `test_runs_csv_append_and_header`
- `test_history_filters_and_sorting`
- `test_history_pagination`
- `test_run_detail_pivot_matches_summarize`
- `test_export_csv_columns_and_order`
- `test_export_json_is_byte_identical_to_source`
- `test_metrics_summary_extraction`
- `test_path_traversal_rejected_for_history_export`

### History preservation and durability

- `test_existing_result_tree_is_not_modified` — snapshot mtimes and hashes before
  and after indexing and browsing.
- `test_nested_result_roots_are_discovered` — the real `results/fusion-*` layout is
  reproduced in a fixture.
- `test_same_run_id_in_two_roots_is_distinct`
- `test_duplicate_run_id_gets_suffix_and_old_file_is_intact`
- `test_atomic_write_keeps_previous_file_on_failure`
- `test_partial_temp_file_is_cleaned_on_startup`
- `test_csv_append_is_locked_across_processes`
- `test_journal_recovery_produces_partial_run`
- `test_cancelled_journal_preserves_rows`
- `test_malformed_and_truncated_files_are_reported_not_deleted`
- `test_history_index_cache_is_rebuildable`
- `test_root_export_archive_contains_originals`
- `test_read_only_legacy_root_cannot_be_written`

### Summary

- `test_pivot_median_and_spread`
- `test_spread_warning_threshold_is_10_percent`
- `test_best_value_highlight`
- `test_group_by_variants`
- `test_last_n_run_ids`
- `test_markdown_output_matches_cli`

### Models

- `test_list_models_parses_openai_shape`
- `test_list_models_empty_response`
- `test_list_models_connection_error_is_structured`
- `test_loaded_model_from_props_build_and_ftype`
- `test_props_unknown_fields_do_not_crash`
- `test_api_key_is_not_echoed`
- `test_api_key_env_missing_is_reported`

### Jobs and streaming

- `test_job_lifecycle_states`
- `test_single_benchmark_slot_returns_409_or_queues`
- `test_cross_client_benchmark_lock_names_holder`
- `test_cancel_before_start`
- `test_cancel_during_run_is_cooperative`
- `test_ab_cancel_kills_process_group_and_runs_teardown`
- `test_event_buffer_sequence_and_replay`
- `test_sse_format_lines_and_keepalive`
- `test_sse_reconnect_with_last_event_id`
- `test_slow_sse_subscriber_is_disconnected`
- `test_sse_client_limit_returns_429`
- `test_idle_socket_timeout_closes_connection`
- `test_polling_fallback_since_seq`
- `test_job_result_paths_are_inside_results_root`
- `test_server_restart_recovers_journal_and_reports_unknown_jobs`

### UI preferences and display

- `test_ui_settings_defaults_and_roundtrip`
- `test_invalid_values_are_clamped_or_dropped`
- `test_web_ui_settings_roundtrip`
- `test_short_label_removes_model_paths`
- `test_run_form_exposes_every_option`
- `test_history_features_are_present`
- `test_table_preferences_and_compare_controls_are_present`

### Web API

Handlers are tested through the real HTTP server on an ephemeral port, not by
calling functions directly, so routing, status codes and headers are covered.

- `test_health_endpoint`
- `test_health_reports_roots_and_skipped_files`
- `test_options_endpoint_schema`
- `test_config_endpoint_hides_secrets`
- `test_profiles_endpoint_whitelist`
- `test_targets_and_suites_endpoints`
- `test_plan_endpoint_matches_dry_run`
- `test_models_get_and_post`
- `test_run_returns_202_and_job_url`
- `test_run_with_dry_run_returns_plan`
- `test_unknown_job_and_run_return_404`
- `test_body_too_large_returns_413`
- `test_query_too_long_returns_413`
- `test_static_file_served_with_correct_type`
- `test_static_path_traversal_rejected`
- `test_symlink_escape_rejected`
- `test_ab_spec_whitelist_rejects_arbitrary_file`
- `test_ab_inline_shell_is_not_accepted`
- `test_cors_headers_absent`
- `test_origin_and_fetch_site_rejected_cross_site`
- `test_host_header_validation_blocks_rebinding`
- `test_mutation_requires_json_content_type_and_token`
- `test_cancel_endpoint`
- `test_literal_key_requires_flag_and_is_redacted`
- `test_response_headers_include_csp_without_external_sources`
- `test_method_not_allowed`
- `test_fuzz_query_and_path_parameters_do_not_crash`

### Reliability and recovery

- `test_benchmark_lock_reclaimed_when_owner_process_is_gone`
- `test_live_benchmark_lock_is_not_reclaimed`
- `test_disk_full_simulation_reports_error_without_corruption`
- `test_results_root_not_writable_fails_startup`
- `test_graceful_shutdown_flushes_journal`
- `test_schema_v1_and_v2_records_read_side_by_side`
- `test_unknown_metric_is_rendered_and_compared_generically`
- `test_partial_run_status_is_not_reported_as_completed`
- `test_run_id_factory_is_injectable_for_determinism`
- `test_windows_atomic_replace_and_locking` (skipped on non-Windows)

### TUI state machine

- `test_initial_state_uses_registry_defaults`
- `test_field_validation_focuses_first_error`
- `test_preview_effect_and_rendering`
- `test_run_transitions_to_running`
- `test_job_event_appends_log_and_rows`
- `test_cancel_confirmation`
- `test_retry_after_failure_repopulates_form`
- `test_history_selection_and_compare`
- `test_plain_renderer_snapshot`

## Layer 3: integration tests with the fake server

These tests do not need a GPU or a real model. The fake server returns llama.cpp
style `timings` so the rows and assertions are realistic.

| Test | Flow |
|---|---|
| `test_cli_health_run_end_to_end` | `bench.py --tests health` against fake server, assert CSV and JSON |
| `test_cli_prefill_decode_run` | deterministic rows, depth and metric names |
| `test_cli_spec_decode_acceptance_rows` | `prefill_tps`, `decode_tps`, `mtp_acc`, spread |
| `test_cli_cache_bust_flag` | a warm response sets `cache_bust=False` in detail |
| `test_cli_failed_target_writes_error_row` | server down: row with `value=0`, no crash |
| `test_web_run_end_to_end` | POST run, consume SSE until done, compare artifacts with CLI |
| `test_web_history_after_run` | the new run appears in history with metrics |
| `test_web_compare_after_two_runs` | pivot labels and best value |
| `test_web_cancel_end_to_end` | long case cancelled, status and partial log |
| `test_web_ab_job_with_safe_spec` | A/B against fake arms using a no-op launch spec |
| `test_web_hammer_job_stops` | short hammer run against fake server, counters increment |
| `test_web_nested_root_history` | a fixture with `results/fusion-*/run-*.json` appears in history and detail |
| `test_web_restart_recovers_partial_run` | kill during a run, restart, journal becomes `partial` |
| `test_cli_lock_blocks_web_run` | a CLI run holds the lock; the web returns `benchmark_busy` |
| `test_web_lock_blocks_cli_run` | the reverse direction; both messages name the holder |
| `test_concurrent_csv_writers_do_not_lose_rows` | two processes append under the writer lock |
| `test_slow_sse_client_does_not_grow_memory` | a client stops reading; the server disconnects it |
| `test_ab_cancel_tears_down_children` | a spec with a child process is cancelled and the child is gone |

The A/B integration test uses a spec whose arms are already running fake servers and
whose launch/teardown templates are empty. Shell execution is therefore not part of
the default test suite. A separate, opt-in test (`PERF_BENCH_SHELL_TESTS=1`) checks
template rendering with harmless `echo` commands.

## Layer 4: client parity tests

Parity is enforced mechanically, not by review.

1. **Option set parity.** The registry is the single list. Tests assert:
   - CLI parser flags == registry flags;
   - `GET /api/options` fields == registry names;
   - TUI field list == registry names;
   - the web form's input names in `index.html` == registry names (static HTML
     parse with `html.parser`).
2. **Default parity.** For a fixed config fixture, build a plan via:
   - `bench.py --dry-run`,
   - `plan.build(defaults, config)`,
   - `POST /api/plan` with an empty body,
   - TUI initial state -> plan.
   Compare the normalized plans field by field.
3. **Capability parity.** A table in `tests/python/test_parity.py` maps each
   capability from [functional-spec.md](functional-spec.md) to an implementation
   marker. Missing markers fail the test. This catches a new benchmark option that
   is wired to the CLI only.
4. **Artifact parity.** A run through the web job and a run through the CLI against
   the same fake server produce the same row keys and the same CSV header; timings
   and run ids are normalized before comparison.

## Layer 5: frontend tests

Two levels, both optional in environments without Node:

- **Pure JavaScript modules** (`format.js`, pivot helpers, chart path generation)
  are tested with Node's built-in test runner:
  `node --test perfbench/clients/web/static/js/*.test.js`. If `node` is absent the
  target prints a skip message and exits `0` in `make test-js-optional`, while
  `make test` remains Python-only.
- **DOM-level smoke** is checked with a Python `html.parser` test: required element
  ids, labels for every input, no inline event handlers, no external script URLs,
  and a CSP that allows only self-hosted assets.
- A manual checklist covers routing, SSE reconnect, cancel, export, responsive
  breakpoints and keyboard navigation. It is stored in `docs/web-ui.md` and checked
  before a release.
- Optional Playwright smoke (`PERF_BENCH_E2E=1`) starts the server against the fake
  inference server and checks the primary flow: open, preview, run, history, detail,
  compare, cancel. It is not a required dependency and is skipped when the package is
  absent.

## Layer 6: performance and soak tests

These are run before a release, not on every unit test run.

| Test | Threshold |
|---|---|
| `test_history_index_1000_runs` | index cold start under 5 s on the test machine; warm refresh under 500 ms |
| `test_history_page_latency` | list page under 300 ms with 1000 runs and 10 roots |
| `test_raw_rows_5000` | page response under 500 ms and under 5 MiB |
| `test_long_job_sse_reconnect` | a 10-minute fake job survives three browser reconnects with no missing rows |
| `test_24h_soak` | optional nightly: repeated jobs, no file descriptor, thread or memory growth |
| `test_large_run_file` | a 100k-row run detail is paginated and never loaded whole into the browser |

## Layer 7: manual acceptance checklist

Run on a machine with a real llama-swap server.

1. `bench.py --target local --model <id> --tests health,decode --repeat 1` works and
   writes files.
2. `tui.py` starts, selects the same target and model, runs the same suites, shows
   live rows and saves equivalent files.
3. `web.py` starts, the Run form is prefilled with the same defaults, the model
   dropdown lists the live models, **Preview plan** matches the CLI dry run.
4. Running from the web produces a history entry with the same metrics as the CLI.
5. Cancel works from web and TUI; no zombie worker thread remains and no partial
   run is shown as complete.
6. Compare two runs, save markdown, export CSV and JSON.
7. A/B and probe screens run a saved spec; load screen saturates a second model.
8. Kill the server during a run, restart it: history is intact, the interrupted job
   is recovered as `partial` with its journal, and no corrupt JSON is listed.
9. Point a history root at the real `results/` tree: all top-level and nested
   `fusion-*` runs are visible, and their files are byte-identical before and after.
10. Start a CLI run and try a web run: the web refuses with `benchmark_busy` and the
    holder's identity; repeat in the other direction.
11. Stop reading an SSE stream: the server disconnects the slow client and the page
    switches to polling without losing rows.
12. Bind to a non-loopback address without `--allow-remote`: startup is refused.

## Acceptance criteria

- Every characterization test passes unchanged after the refactor.
- Every option in the registry appears in the CLI, TUI and web; the parity tests
  fail if one is added to only one client.
- The web form's initial plan equals `bench.py --dry-run` with the same config.
- `python3 -m unittest discover -s tests/python -v` passes with no third-party
  packages, no network and no GPU.
- `install.sh` and `install.ps1` still install the CLI launchers; the new launchers
  are additive.
- `results/runs.csv` and `results/run-*.json` from before the change are readable by
  the new history reader.
- Existing result files, including nested roots, are never modified by indexing,
  browsing or exporting.
- A run started in the same second as another never overwrites it.
- A crash or cancel never leaves a truncated canonical run file; the journal
  preserves the measured rows with an explicit status.
- A benchmark cannot run concurrently across CLI, TUI and web.
- No endpoint executes a command supplied in a request body.
- The server binds loopback by default and refuses a non-loopback bind without
  `--allow-remote`.
- Cross-site and DNS-rebinding requests are rejected; mutating requests require the
  request token and a JSON content type.
- The history index handles 1000 runs across 10 roots within the performance
  thresholds.
- The suite passes on Linux, WSL and Windows with Python 3.9 and 3.12.

## Coverage targets

- Core plan, results and summary modules: at least 90% line coverage.
- Web API handlers: at least 85%.
- Job manager and cancellation: at least 85%.
- TUI state machine: at least 80%; renderers are covered by smoke tests rather than
  a percentage.
- No coverage requirement for the measurement math itself beyond the existing
  behavior tests, because it is unchanged.
