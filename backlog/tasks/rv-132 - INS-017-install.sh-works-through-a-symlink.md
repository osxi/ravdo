---
id: RV-132
title: '[INS-017] install.sh works through a symlink'
status: In Progress
assignee:
  - '@rv132'
created_date: '2026-11-09 04:09'
updated_date: '2026-11-25 02:29'
labels:
  - P3
  - size-S
  - lane-install
milestone: m-3
dependencies:
  - RV-5
priority: low
type: bug
ordinal: 129000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-5: install.sh does not resolve a symlinked invocation, and it was only run under macOS /bin/sh.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ln -s <checkout>/install.sh ~/bin/x; x dir --yes installs from the real checkout
- [ ] #2 The install.sh tests pass under dash
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv132: provider claude, model haiku, effort medium.
<!-- SECTION:NOTES:END -->
