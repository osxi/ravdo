---
id: RV-278
title: >-
  [PRC-117] Worker approve judges a path attached after punctuation in a short
  option
status: To Do
assignee: []
created_date: '2026-11-29 22:17'
updated_date: '2026-12-20 22:43'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 275000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-258.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `python3 scripts/x.py -Wl,/etc/x` escalates under `allow = ["python3 scripts/*"]`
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 3, approvals lane: claude sonnet high. Cap differential runs at 4000 lines with a timeout.
<!-- SECTION:NOTES:END -->
