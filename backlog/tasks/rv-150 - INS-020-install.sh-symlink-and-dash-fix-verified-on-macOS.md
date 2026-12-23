---
id: RV-150
title: '[INS-020] install.sh symlink and dash fix verified on macOS'
status: Done
assignee: []
created_date: '2026-11-25 03:10'
updated_date: '2026-12-23 13:09'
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
- [x] #1 ln -s <checkout>/install.sh ~/bin/x; x dir --yes installs on macOS /bin/sh and the install.sh tests pass there
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
- [x] #6 check --full is green
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0250 (docs/records/cir/0250-rv-339-ci-for-outside-contributors-hosted-runners-macos-pinned-actions.md): the install.sh tests, symlinked runs included, passed on macOS /bin/sh in hosted CI run 51205406257.
<!-- SECTION:FINAL_SUMMARY:END -->
