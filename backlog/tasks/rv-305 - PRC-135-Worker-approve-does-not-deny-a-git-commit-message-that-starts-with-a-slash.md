---
id: RV-305
title: >-
  [PRC-135] Worker approve does not deny a git commit message that starts with a
  slash
status: To Do
assignee: []
created_date: '2026-12-19 22:55'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 302000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-279.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git commit -m "/api returns 404"` is not denied while `git commit -F /etc/x` is still not allowed
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
