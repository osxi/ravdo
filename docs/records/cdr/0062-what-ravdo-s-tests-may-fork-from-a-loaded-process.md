---
id: decision-cdr-62
title: 'CDR-0062: What ravdo''s tests may fork from a loaded process'
date: '2026-12-31'
status: proposed
---

# CDR-0062: What ravdo's tests may fork from a loaded process

Status: proposed

**Context.** RV-432 asks for three separate verdicts on forking from a server that is loaded before
any test: bundled Python adapters, this repository's `ravdo` commands, and the test modules. A
candidate is a go when its modules use at least 25% less CPU in the median of five one-job runs on an
idle machine and a test answers every isolation question.

**Modules, chosen before any time was measured.** From a count of process starts in the fast tier,
which is the tier the verdicts are about:

- *Adapters:* modules whose test process starts a bundled adapter at least five times outside a
  conformance suite. test_board_commands, test_cli_bridge, test_flat_files, test_preset_profile,
  test_records_store, test_renumber_tasks, test_shared_main_off, test_sqlite_board,
  test_telemetry_store, test_worker_claim_boards, test_worker_land_boards, test_workflow_root.
- *Commands:* modules whose test process starts this repository's `ravdo` at least five times.
  test_gitattributes, test_preset_setup, test_presets, test_setup, test_worker_land,
  test_worker_traces, test_worker_two_repositories, test_workflow_root, test_workflow_switch.
- *Test modules:* all 133 except the sixteen below. The 25 of them that `tests/durations.json` gives
  0.5 s or less are reported too, but do not decide.
- *Real as a whole, for all three:* test_check_runner, test_cpu_share, test_dispatch,
  test_framework_interrupted, test_framework_interrupted_commit, test_framework_switch,
  test_godot_shards, test_headless, test_install, test_install_stopped, test_preset_tools,
  test_upgrade_stopped (signals, sessions, time limits), test_startup, test_support,
  test_worker_imports (what a start loads), test_worker_sandbox (sandbox).

**Decision.** Open until the measurement.
**Links.** RV-432, ADR-0007, CDR-0053, CDR-0044
**Acceptance.** Pending human review; record the date, evidence and linked task outcome here.
