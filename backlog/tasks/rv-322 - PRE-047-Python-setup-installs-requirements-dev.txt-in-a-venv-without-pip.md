---
id: RV-322
title: '[PRE-047] Python setup installs requirements-dev.txt in a venv without pip'
status: To Do
assignee: []
created_date: '2026-12-21 16:50'
updated_date: '2026-12-21 19:50'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 319000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-307.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 in a venv created by uv without pip, setup installs requirements-dev.txt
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
Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W3, sonnet medium; RV-329 folds in at RV-336. Synthetic local packages only, no network.
<!-- SECTION:NOTES:END -->
