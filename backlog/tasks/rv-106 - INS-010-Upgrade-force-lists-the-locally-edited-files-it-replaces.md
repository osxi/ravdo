---
id: RV-106
title: '[INS-010] Upgrade --force lists the locally edited files it replaces'
status: Done
assignee:
  - '@rv128'
created_date: '2026-11-01 19:51'
updated_date: '2026-11-12 02:55'
labels:
  - P2
  - size-S
  - lane-install
milestone: m-3
dependencies:
  - RV-4
priority: medium
type: feature
ordinal: 104000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`ravdo upgrade --force` names the locally edited managed files it replaces.

## Why (user value)
Found in the RV-100 scratch run (2026-11-01). The refusal lists the edited files, but after --force the output says only "upgraded" and the edit is gone from the working tree. A user cannot tell what was overwritten without reading git history.

## Scope
Print "replaced N locally edited managed files:" plus the list on a forced upgrade, and say the previous contents are in the commit before the upgrade commit.

## Out of scope
Backup files; keeping local edits.

## Verification
Extend the force e2e test to assert the list is printed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A forced upgrade prints each locally edited managed file it replaced
- [x] #2 The e2e force test asserts the output
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Forced upgrade lists the replaced locally edited files. CIR-0061.
<!-- SECTION:FINAL_SUMMARY:END -->
