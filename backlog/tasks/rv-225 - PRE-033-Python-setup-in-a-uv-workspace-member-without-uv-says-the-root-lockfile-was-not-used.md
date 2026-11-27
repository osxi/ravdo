---
id: RV-225
title: >-
  [PRE-033] Python setup in a uv workspace member without uv says the root
  lockfile was not used
status: To Do
assignee: []
created_date: '2026-11-27 23:24'
labels:
  - P3
  - size-S
milestone: m-3
dependencies: []
priority: low
type: bug
ordinal: 222000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-208.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 without uv on PATH, setup in a member whose uv.lock is at the workspace root names the unused lockfile, or fails when there is no requirements-dev.txt
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
