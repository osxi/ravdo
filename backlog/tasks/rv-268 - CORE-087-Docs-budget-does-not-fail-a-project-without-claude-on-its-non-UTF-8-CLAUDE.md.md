---
id: RV-268
title: >-
  [CORE-087] Docs budget does not fail a project without claude on its non-UTF-8
  CLAUDE.md
status: To Do
assignee: []
created_date: '2026-11-29 05:20'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 265000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-236.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `docs-budget` exits zero in a codex-only project whose `CLAUDE.md` is non-UTF-8, has no ravdo block and is otherwise within budget
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
