---
id: RV-109
title: '[CORE-064] command_conformance.scratch() leaves no temp projects'
status: To Do
assignee: []
created_date: '2026-11-03 02:05'
updated_date: '2026-11-04 22:20'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-3
dependencies: []
priority: medium
ordinal: 107000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up of RV-105: scratch() leaks ravdo-conformance-* projects; contain_temp hides it.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Running command conformance leaves no new entries in TMPDIR; setUpModule/contain_temp removed from tests/test_command_conformance.py
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
