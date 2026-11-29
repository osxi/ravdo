---
id: RV-277
title: >-
  [PRC-116] A guarded changelog moved since its release tag does not silently
  lose the tag comparison
status: To Do
assignee: []
created_date: '2026-11-29 21:55'
updated_date: '2026-11-29 21:55'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 274000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-257.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 after a tagged changelog is moved, `check` compares or names the released sections that no tag holds under the new path
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
