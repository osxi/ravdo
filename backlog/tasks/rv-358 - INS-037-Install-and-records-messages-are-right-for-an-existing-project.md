---
id: RV-358
title: '[INS-037] Install and records messages are right for an existing project'
status: Done
assignee:
  - '@rv358'
created_date: '2026-12-23 17:09'
updated_date: '2026-12-23 18:45'
labels:
  - P2
  - size-S
  - lane-install
milestone: m-10
dependencies: []
priority: medium
type: bug
ordinal: 355000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the first migration of an existing project to ravdo v0.3.1 (RV-27).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 init on a folder whose .ravdo/ holds only leftover files (no .ravdo/ravdo, no ravdo.toml) does not claim ravdo is installed, and never deletes a file it does not recognize
- [x] #2 the generated records index names a guide path that exists in an installed project and in self mode
- [x] #3 when init skips the kickoff task, its closing message does not say to run the kickoff
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv358: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
init no longer calls a leftover .ravdo folder an install, the records index names a guide that exists, and a skipped kickoff is not announced. Merged as 05fc588; check --full and hosted CI passed. Not verified: a hand run on a real existing project. No CIR needed (CDR-0038).
<!-- SECTION:FINAL_SUMMARY:END -->
