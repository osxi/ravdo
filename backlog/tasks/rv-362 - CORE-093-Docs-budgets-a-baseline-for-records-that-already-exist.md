---
id: RV-362
title: '[CORE-093] Docs budgets: a baseline for records that already exist'
status: In Progress
assignee:
  - '@rv362'
created_date: '2026-12-23T17:09:00Z'
updated_date: '2026-12-23T19:53:30Z'
field_updated_at:
  status: '2026-12-23T19:53:30.028Z'
  assignee: '2026-12-23T19:53:30.028Z'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-11
dependencies: []
priority: low
ordinal: 359000
workflow_history:
  - at: '2026-12-23T19:53:30Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the first migration of an existing project to ravdo v0.3.1 (RV-27).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a project can accept existing over-budget records without raising the limit for new ones
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
