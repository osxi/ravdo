---
id: RV-394
title: >-
  [CORE-108] The privacy scan reads code files whose names have non-ASCII
  letters
status: To Do
assignee: []
created_date: '2026-12-24T15:09:31Z'
labels:
  - P2
milestone: m-11
dependencies: []
priority: medium
type: bug
ordinal: 391000
workflow_history:
  - at: '2026-12-24T15:09:31Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-376.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a synthetic key in a committed code file named with an accented letter fails `ravdo scan`
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
