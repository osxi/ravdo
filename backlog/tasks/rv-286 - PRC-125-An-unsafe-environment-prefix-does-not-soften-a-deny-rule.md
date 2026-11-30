---
id: RV-286
title: '[PRC-125] An unsafe environment prefix does not soften a deny rule'
status: To Do
assignee: []
created_date: '2026-11-30 00:52'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 283000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-282.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `GIT_DIR=x git push` is denied, so `--once` is refused for it (today it escalates and `--once` is accepted; unchanged by this slice)
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
