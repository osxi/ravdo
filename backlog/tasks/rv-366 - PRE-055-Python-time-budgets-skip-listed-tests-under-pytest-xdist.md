---
id: RV-366
title: '[PRE-055] Python time budgets skip listed tests under pytest-xdist'
status: To Do
assignee: []
created_date: '2026-12-23 18:31'
labels:
  - P3
milestone: m-11
dependencies: []
priority: low
ordinal: 363000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-351. xdist workers do not see the skip list; a Known limitation in presets.md.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 With -n 2, a listed test does not run in the fast tier and check passes
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
