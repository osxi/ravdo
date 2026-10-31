---
id: RV-90
title: '[CORE-054] Pathless records-store views survive a fresh clone'
status: To Do
assignee: []
created_date: '2026-10-31 05:19'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: low
type: bug
ordinal: 88000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-60 (CIR-0016).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 records check passes on a fresh clone of a project with a pathless store, without running sync first
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
