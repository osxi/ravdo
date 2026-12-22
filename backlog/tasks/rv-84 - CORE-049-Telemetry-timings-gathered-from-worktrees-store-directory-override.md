---
id: RV-84
title: '[CORE-049] Telemetry timings gathered from worktrees; store directory override'
status: Done
assignee:
  - '@rv84'
created_date: '2026-10-31 04:42'
updated_date: '2026-12-22 17:19'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: low
type: feature
ordinal: 82000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Check and test timings recorded in a worker worktree reach the central store at harvest, and the store directory can be redirected.

## Why (user value)
Wall time per slice is complete instead of covering only the coordinator checkout, and tests can isolate telemetry.

## Scope
Harvest imports timing records from the ignored telemetry directory of the main checkout and each task worktree, idempotent by record id, filtered to the harvested tasks unless --all. An environment variable (documented in the telemetry help) overrides the store directory for tests and CI.

## Out of scope
The per-user store (RV-14).

## Verification
Failing test first with two synthetic worktrees.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 harvest imports worktree timing records once; a second harvest adds none
- [x] #2 the override variable redirects the store and is covered by a test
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
Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W2, sonnet medium.

Launched rv84: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0242 (docs/records/cir/0242-rv-84-harvest-gathers-worktree-timings-and-the-store-directory-can-be-redirected.md). No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
