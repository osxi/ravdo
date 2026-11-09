---
id: RV-23
title: '[EN-002] ruff lint and format for ravdo''s own code'
status: Done
assignee:
  - '@rv23'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:58'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-1
dependencies:
  - RV-1
priority: low
type: chore
ordinal: 23000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Replace the compileall lint with ruff (dev-only, pinned in requirements-dev.txt) for ravdo's own code and tests.

## Why (user value)
Consistent style; consuming projects still need nothing but Python.

## Scope
ruff.toml (line length 100, E/F/W/I/B/UP), `lint` and `format` commands, a one-time format of the tree.

## Out of scope
Making ruff a requirement of installed projects.

## Verification
`ravdo check` runs ruff; doctor reports it as info for ravdo itself.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ruff config and pinned dev requirements exist
- [x] #2 `lint` and `format` run ruff and `check` stays green
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Implemented pinned Ruff 0.14.3 for repository-only lint/format (100 columns; E/F/W/I/B/UP; py311), one-time tree formatting, README dev setup, and informational self-mode doctor reporting. RED captured for doctor availability regression; GREEN: 26 dispatch tests and all 151 full tests. Final format unchanged; check --jobs 4 printed All checks passed. (16s). Full test --jobs 4 reproduces existing RV-52 inherited RAVDO_JOBS isolation failure; left outside this task. Worker handoff and CIR draft: reports/rv-23-handoff.md. Coordinator retains Done and full merge gate.

Review fixes: rebased onto main 0d762b9, preserving all merged logic (including newer RV-2 installer). Ruff formatting applied to main logic and new modules; retained line-local spelling fixture exemptions. Rebased implementation 6edde25. Full test --full --jobs 4: 182 tests, OK (RV-52 fixed by main). Final format and check --jobs 4: All checks passed. (23s). Updated handoff: reports/rv-23-handoff.md. No new follow-ups; remains In Progress for coordinator.
<!-- SECTION:NOTES:END -->
