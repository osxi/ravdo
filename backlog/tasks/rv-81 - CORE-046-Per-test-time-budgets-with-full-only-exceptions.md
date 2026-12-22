---
id: RV-81
title: '[CORE-046] Per-test time budgets with full-only exceptions'
status: Done
assignee:
  - '@rv81'
created_date: '2026-10-31 04:42'
updated_date: '2026-12-22 21:07'
labels:
  - P3
  - size-M
  - lane-core
milestone: m-1
dependencies: []
priority: low
type: feature
ordinal: 79000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A project can cap each fast-tier test and list reasoned full-only exceptions; check enforces it.

## Why (user value)
The fast check stays fast as the suite grows, and slow tests are named and justified instead of silently slowing every worker.

## Scope
Optional [check.time_budget] (off by default): fast limit in seconds, exceptions file mapping a test to a one-line reason. One overrun warns; a repeat of the previous recorded fast run or a hard limit fails. Stale or unexplained exceptions are rejected. `check --no-time-budgets` skips the limits for slower hosted machines. Recorded timings feed balancing across parallel shards where a stack preset supports sharding (RV-17).

## Out of scope
Stack-specific test runners and sharding (presets).

## Verification
Failing test first; check with a seeded slow test.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 with the key unset behavior is unchanged
- [x] #2 one overrun warns, a repeat or a hard-limit overrun fails, an exception skips the fast tier and runs under --full
- [x] #3 an exception naming an unknown test or lacking a reason fails the check
- [x] #4 check --no-time-budgets skips the limits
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
Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W3, sonnet medium.

RV-337 proposed the same per-test budget as EN-014 (a fast test over the budget fails unless marked slow); not filed, this task covers it.

Launched rv81: provider claude, model sonnet, effort medium.

The human accepted CDR-0030 on 2026-12-22.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0245 (docs/records/cir/0245-rv-81-per-test-time-budgets-with-full-only-exceptions.md). CDR-0030 proposed, waiting for the human (review-debt). Follow-up RV-351.
<!-- SECTION:FINAL_SUMMARY:END -->
