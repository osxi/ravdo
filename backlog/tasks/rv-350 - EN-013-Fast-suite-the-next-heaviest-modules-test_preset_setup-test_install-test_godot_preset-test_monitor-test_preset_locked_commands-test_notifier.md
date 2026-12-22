---
id: RV-350
title: >-
  [EN-013] Fast suite: the next heaviest modules (test_preset_setup,
  test_install, test_godot_preset, test_monitor, test_preset_locked_commands,
  test_notifier)
status: Done
assignee:
  - '@rv350'
created_date: '2026-12-22 16:44'
updated_date: '2026-12-22 23:18'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-10
dependencies: []
priority: high
type: feature
ordinal: 347000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-337.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 fast-suite wall time on a 4-core idle machine is under 60s
- [x] #2 each moved case keeps an assertion in a unit test or a slow-marked test
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Batch 13 (added by the human 2026-12-22, AskUserQuestion): Claude worker, sonnet high, W3. Also carries the rest of RV-337 criterion #3: install and upgrade end-to-end tests that still run in the fast suite. Report module and wall time before and after in the CIR.

Launched rv350: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0248 (docs/records/cir/0248-rv-350-the-fast-suite-copies-installs-and-leaves-end-to-end-tests-to-the-full-run.md). Criterion #1 (60s) not met: 87 to 98s idle, from 148s. The human set 120s/300s for v0.3.0; 60s moves to RV-352.
<!-- SECTION:FINAL_SUMMARY:END -->
