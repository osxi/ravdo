---
id: RV-338
title: '[CORE-088] check fails fast and shares the machine''s CPUs across workers'
status: To Do
assignee: []
created_date: '2026-12-21 19:23'
updated_date: '2026-12-21 19:50'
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
- [ ] #1 check runs format and lint first and stops before test when either fails
- [ ] #2 Concurrent checks share the cores: a machine-wide cap or a per-worker split, documented
- [ ] #3 Worker check timings are harvested so check time no longer reads 0 (RV-84)
- [ ] #4 Budgets enforced by check: fast under 60s, full under 3 minutes uncontended (RV-81)
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W4, sonnet high, after RV-81 and RV-84.
<!-- SECTION:NOTES:END -->
