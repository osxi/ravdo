---
id: RV-366
title: '[PRE-055] Python time budgets skip listed tests under pytest-xdist'
status: In Progress
assignee:
  - '@rv366'
created_date: '2026-12-23T18:31:00Z'
updated_date: '2026-12-23T21:25:05Z'
field_updated_at:
  status: '2026-12-23T21:25:05.032Z'
  assignee: '2026-12-23T21:25:05.032Z'
  content: '2026-12-23T21:25:05.033Z'
labels:
  - P3
milestone: m-11
dependencies: []
priority: low
ordinal: 363000
workflow_history:
  - at: '2026-12-23T21:25:05Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-351. xdist workers do not see the skip list; a Known limitation in presets.md.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 With -n 2, a listed test does not run in the fast tier and check passes
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv366: provider claude, model sonnet, effort medium, headless launcher. Verified by the coordinator with pytest 9.2.0, with and without xdist.
<!-- SECTION:NOTES:END -->
