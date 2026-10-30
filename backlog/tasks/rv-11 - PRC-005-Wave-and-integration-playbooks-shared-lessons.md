---
id: RV-11
title: '[PRC-005] Wave and integration playbooks, shared lessons'
status: To Do
assignee: []
created_date: '2026-10-30 03:11'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-4
dependencies:
  - RV-7
  - RV-9
priority: medium
ordinal: 11000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Write wave.md, integration.md and the shared lessons.md.

## Why (user value)
The loop that makes the process work (pick, approve, delegate, review, integrate, record) is written down once and kept current.

## Scope
Wave: pick ready disjoint slices, approval table, claim, launch, watch, review and correction rounds. Integration: one at a time, merge --no-ff, check for conflict markers, `check --full`, telemetry outcomes, CIR, follow-ups with criteria, gate label, worktree cleanup, push per policy and reading CI after. Lessons: the generic ones learned in the source project, scrubbed of project names.

## Out of scope
Telemetry commands (CORE-004 onward) are referenced when they land.

## Verification
Doc test from PRC-001; the leak check (EN-001) over the new docs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 wave.md and integration.md describe the loop with the exact ravdo commands
- [ ] #2 lessons.md holds the generic lessons and none of the source project's names
- [ ] #3 Project lessons stay in the project's docs/process/lessons.md
<!-- AC:END -->
