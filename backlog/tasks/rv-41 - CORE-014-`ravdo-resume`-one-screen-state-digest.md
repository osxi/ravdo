---
id: RV-41
title: '[CORE-014] `ravdo resume`: one-screen state digest'
status: In Progress
assignee:
  - '@rv41'
created_date: '2026-10-31 00:46'
updated_date: '2026-10-31 03:20'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-8
dependencies:
  - RV-28
ordinal: 41000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Print everything a fresh session needs after a /clear in one screen.

## Why (user value)
Resuming costs one command instead of reading the board, CIRs, handoffs and git log.

## Scope
In-progress tasks with their latest notes, open handoffs and whether each ends in HANDOFF COMPLETE, the last 5 commits, worktrees, check status from reports/check/, due gates. Plain text by default, --json for plugins. Optional --write to reports/resume.md.

## Out of scope
Deciding what to do next (that is `ready`).

## Verification
Unit tests on a fixture repo; output stays under a line budget.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 resume prints in-progress tasks, handoff state, recent commits, worktrees, last check result and due gates
- [ ] #2 Output is capped at a documented line count and --json is stable
- [ ] #3 --write saves reports/resume.md; delegation.md Context section points to resume
<!-- AC:END -->
