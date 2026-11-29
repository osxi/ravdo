---
id: RV-246
title: '[INS-023] A terminated init leaves nothing that blocks a retry'
status: To Do
assignee: []
created_date: '2026-11-29 01:10'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 243000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-216.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 an init ended by SIGTERM or SIGHUP after copying the framework leaves no `.ravdo/` or `ravdo.toml` it created
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
