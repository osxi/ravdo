---
id: RV-364
title: >-
  [CORE-094] Files the worker sandbox holds stay held when the host replaces
  them
status: To Do
assignee: []
created_date: '2026-12-23 18:05'
labels:
  - security
milestone: m-11
dependencies: []
ordinal: 361000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From RV-343. The sandbox holds a single file only until the host replaces it; the next worker command is held again. Known gap in SECURITY.md and CDR-0035.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A worker command that is already running cannot write HEAD, index or packed-refs after a commit, branch switch or gc in the main checkout, or worker commands detect that it did
- [ ] #2 It cannot read a credential file that the host replaced, such as ~/.claude.json
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
