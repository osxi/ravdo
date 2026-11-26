---
id: RV-178
title: '[CORE-073] Derive pass cost does not grow by two git calls per merged task'
status: To Do
assignee: []
created_date: '2026-11-26 04:08'
updated_date: '2026-11-26 04:40'
labels:
  - P3
  - size-S
milestone: m-5
dependencies: []
priority: low
type: feature
ordinal: 175000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a second harvest over an unchanged repository runs a number of git subprocesses independent of the merged task count
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
