---
id: RV-90
title: '[CORE-054] Pathless records-store views survive a fresh clone'
status: In Progress
assignee:
  - '@rv90'
created_date: '2026-10-31 05:19'
updated_date: '2026-11-25 02:28'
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

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv90: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
