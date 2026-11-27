---
id: RV-220
title: '[PRE-031] Rust test, lint and format are checked against real Cargo'
status: To Do
assignee: []
created_date: '2026-11-27 23:06'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: chore
ordinal: 217000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-206.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 with real Cargo and a stale Cargo.lock, the rust preset's test, lint and format leave it byte for byte unchanged
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
