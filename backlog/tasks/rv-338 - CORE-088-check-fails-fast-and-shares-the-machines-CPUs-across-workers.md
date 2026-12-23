---
id: RV-338
title: '[CORE-088] check fails fast and shares the machine''s CPUs across workers'
status: Done
assignee:
  - '@rv338'
created_date: '2026-12-21 19:23'
updated_date: '2026-12-23 13:08'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-10
dependencies:
  - RV-81
  - RV-84
priority: medium
type: feature
ordinal: 335000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Today a 0.2s lint failure waits out a 5-minute test run, and 3 workers each running `check --jobs 4` plus the coordinator's `--full` share 4 CPUs. RV-84 (worker timings) and RV-81 (budgets) feed this.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 check runs format and lint first and stops before test when either fails
- [x] #2 Concurrent checks share the cores: a machine-wide cap or a per-worker split, documented
- [x] #3 Worker check timings are harvested so check time no longer reads 0 (RV-84)
- [x] #4 Whole-suite time limits enforced by check, off by default for other projects; ravdo sets 120s fast and 300s full, uncontended (human, 2026-12-22)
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
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W4, sonnet high, after RV-81 and RV-84.

2026-12-22: the human set 120s fast and 300s full for v0.3.0 (AskUserQuestion) after RV-350 measured 87 to 98s fast and 212s full, idle. 60s is RV-352. Criterion #3 already holds: RV-84's own harvest imported 13 records (CIR-0242).

Launched rv338: provider claude, model sonnet, effort high.

The human accepted CDR-0031, 0032 and 0033 on 2026-12-22.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0249 (docs/records/cir/0249-rv-338-check-fails-fast-shares-cpus-and-caps-the-suite-time.md). Follow-up: RV-353. Three CDRs proposed.
<!-- SECTION:FINAL_SUMMARY:END -->
