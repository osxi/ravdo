---
id: RV-115
title: >-
  [PRC-027] Worker conformance covers the optional read and answer launcher
  verbs
status: To Do
assignee: []
created_date: '2026-11-04 22:28'
updated_date: '2026-11-09 03:58'
labels:
  - P3
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: low
type: chore
ordinal: 113000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-104 added optional read and answer launcher verbs, covered only by test_approvals.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ravdo worker conformance exercises both verbs when the launcher lists them and skips them otherwise
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
