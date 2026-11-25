---
id: RV-150
title: '[INS-020] install.sh symlink and dash fix verified on macOS'
status: To Do
assignee: []
created_date: '2026-11-25 03:10'
labels:
  - P3
  - size-S
  - lane-install
milestone: m-3
dependencies: []
priority: low
type: chore
ordinal: 147000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-132: the symlink resolution (readlink without -f) was only run on Linux and dash.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ln -s <checkout>/install.sh ~/bin/x; x dir --yes installs on macOS /bin/sh and the install.sh tests pass there
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
- [ ] #6 check --full is green
<!-- DOD:END -->
