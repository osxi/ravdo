---
id: RV-331
title: '[PRC-153] Worker approve judges a path after a space in a quoted long option'
status: To Do
assignee: []
created_date: '2026-12-21 18:24'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 328000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-318.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `python3 scripts/x.py '--cmd=rm /etc/x'` escalates under `allow = ["python3 scripts/*"]`
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
