---
id: RV-362
title: '[CORE-093] Docs budgets: a baseline for records that already exist'
status: Done
assignee:
  - '@rv362'
created_date: '2026-12-23T17:09:00Z'
updated_date: '2026-12-28T15:21:21Z'
field_updated_at:
  status: '2026-12-23T20:27:51.046Z'
  assignee: '2026-12-23T19:53:30.028Z'
  content: '2026-12-28T15:21:21.913Z'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-11
dependencies: []
priority: low
type: feature
ordinal: 359000
workflow_history:
  - at: '2026-12-23T19:53:30Z'
    from: To Do
    status: In Progress
  - at: '2026-12-23T20:27:51Z'
    from: In Progress
    status: Done
    checked: {ac: [1], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the first migration of an existing project to ravdo v0.3.1 (RV-27).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a project can accept existing over-budget records without raising the limit for new ones
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
docs-budget --baseline accepts existing over-budget CIRs and task descriptions at their size (CDR-0039). Merge e29614f; full check and CI green. Not verified: a real migrated project.
<!-- SECTION:FINAL_SUMMARY:END -->
