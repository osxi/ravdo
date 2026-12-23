---
id: doc-cir-258
title: 'CIR-0258: RV-83: telemetry report by role and date window, with plan quota'
type: other
created_date: '2026-12-23'
---

# CIR-0258: RV-83: telemetry report by role and date window, with plan quota

Status: done 2026-12-23 · Tasks: RV-83 · Decisions: none new

**Scope / outcome.** Harvest tags attempts `worker` or `planner` by checkout. `telemetry report` shows workers by default, takes `--role` and `--since`, shows the peak plan quota per window for Codex apart from cost, and refuses unknown options.

**Verification.** RED then GREEN in `test_telemetry_report_filters`; affected modules in full. By the coordinator on real local data: 1,406 Codex quota entries had the assumed shape, and `--bogus` exits 2. `check --full` passed (228s); hosted CI passed, macOS included.

**Deviations.** The long-context price tier was dropped from the task before the build.

**Discoveries and limits.** Role follows the checkout, so task work done in the main checkout counts as `planner`. Quota is the highest percent seen per window length, not one row per window.

**Follow-ups** None.

## Integration notes (coordinator)

Merged as b4d00da (claude sonnet medium), checked together with the README header change (95eb00a).
