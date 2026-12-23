---
id: RV-56
title: '[PRE-007] Presets contribute dependency license findings'
status: Done
assignee:
  - '@rv56'
created_date: '2026-10-31T01:24:00Z'
updated_date: '2026-12-23T22:40:53Z'
field_updated_at:
  status: '2026-12-23T22:40:53.083Z'
  assignee: '2026-12-23T22:08:32.300Z'
  content: '2026-12-23T22:40:53.083Z'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 56000
workflow_history:
  - at: '2026-12-23T22:08:32Z'
    from: To Do
    status: In Progress
  - at: '2026-12-23T22:40:53Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-38: dependency manifest scanning per stack belongs to presets.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A preset can contribute license findings to the licensing check step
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
Launched rv56: provider claude, model sonnet, effort medium. Verified by the coordinator on a real npm project (166 dependencies).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A preset can report dependency licenses through [commands].licenses (CDR-0043); the Node preset does, for npm lockfiles. Merge 3e0c45f; full check and CI green, and tried on a real npm project with 166 dependencies. Follow-up: RV-369. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
