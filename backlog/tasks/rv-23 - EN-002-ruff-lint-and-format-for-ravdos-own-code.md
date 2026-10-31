---
id: RV-23
title: '[EN-002] ruff lint and format for ravdo''s own code'
status: In Progress
assignee:
  - '@rv23'
created_date: '2026-10-30 03:11'
updated_date: '2026-10-31 01:46'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-1
dependencies:
  - RV-1
priority: low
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
- [ ] #1 ruff config and pinned dev requirements exist
- [ ] #2 `lint` and `format` run ruff and `check` stays green
<!-- AC:END -->
