---
id: RV-93
title: '[CORE-057] Windows support for the records lock and synthetic store'
status: To Do
assignee: []
created_date: '2026-10-31 05:19'
labels:
  - P3
  - size-M
  - lane-core
milestone: m-9
dependencies: []
priority: low
type: feature
ordinal: 91000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-60 (CIR-0016). Uses POSIX fcntl and os.link.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ravdo records conformance passes on Windows
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
