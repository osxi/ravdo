---
id: RV-84
title: '[CORE-049] Telemetry timings gathered from worktrees; store directory override'
status: To Do
assignee: []
created_date: '2026-10-31 04:42'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: low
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
- [ ] #1 harvest imports worktree timing records once; a second harvest adds none
- [ ] #2 the override variable redirects the store and is covered by a test
<!-- AC:END -->
