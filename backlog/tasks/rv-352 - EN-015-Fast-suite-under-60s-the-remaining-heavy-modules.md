---
id: RV-352
title: '[EN-015] Fast suite under 60s: the remaining heavy modules'
status: To Do
assignee: []
created_date: '2026-12-22 23:18'
labels:
  - P3
  - size-M
  - lane-core
milestone: m-11
dependencies: []
priority: low
type: feature
ordinal: 349000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-350.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 fast-suite wall time on a 4-core idle machine is under 60s with no test removed
- [ ] #2 the suite limits in ravdo.toml drop to match
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
