---
id: RV-55
title: '[CORE-023] ravdo licensing add helper'
status: Done
assignee:
  - '@rv55'
created_date: '2026-10-31T01:24:00Z'
updated_date: '2026-12-23T22:08:29Z'
field_updated_at:
  status: '2026-12-23T22:08:29.330Z'
  assignee: '2026-12-23T20:51:05.977Z'
  content: '2026-12-23T22:08:29.330Z'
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
  - at: '2026-12-23T22:08:29Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-38: compute the hash and append the registry entry and credits line.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Running ravdo licensing add on a file makes the licensing check pass
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv55: provider claude, model sonnet, effort medium, headless launcher (second live pilot of RV-346).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
ravdo licensing add registers a third-party file and its credits line; a refusal writes nothing. Merge ede3a85; full check and CI green. Built by a headless worker (CIR-0260). No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
