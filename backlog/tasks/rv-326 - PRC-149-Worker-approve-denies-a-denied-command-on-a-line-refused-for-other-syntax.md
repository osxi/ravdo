---
id: RV-326
title: >-
  [PRC-149] Worker approve denies a denied command on a line refused for other
  syntax
status: To Do
assignee: []
created_date: '2026-12-21 17:09'
labels:
  - P2
  - size-M
milestone: m-4
dependencies: []
priority: medium
type: feature
ordinal: 323000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-312.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git push ${REMOTE}`, `git push &` and `(git push)` get verdict deny
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
