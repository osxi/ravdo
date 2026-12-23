---
id: RV-55
title: '[CORE-023] ravdo licensing add helper'
status: In Progress
assignee:
  - '@rv55'
created_date: '2026-10-31T01:24:00Z'
updated_date: '2026-12-23T20:51:05Z'
field_updated_at:
  status: '2026-12-23T20:51:05.977Z'
  assignee: '2026-12-23T20:51:05.977Z'
  content: '2026-12-23T20:51:05.977Z'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: low
type: feature
ordinal: 55000
workflow_history:
  - at: '2026-12-23T20:51:05Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-38: compute the hash and append the registry entry and credits line.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Running ravdo licensing add on a file makes the licensing check pass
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
Launched rv55: provider claude, model sonnet, effort medium, headless launcher (second live pilot of RV-346).
<!-- SECTION:NOTES:END -->
