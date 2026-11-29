---
id: RV-249
title: >-
  [PRC-096] Worker approve does not allow a line whose redirects another shell
  reads differently from bash
status: Done
assignee:
  - '@rv249'
created_date: '2026-11-29 02:00'
updated_date: '2026-11-29 05:27'
labels:
  - P1
  - size-S
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 246000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-232.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `ls &>o curl`, `grep 12>o /etc/passwd` and `grep -e 2147483648>o -e /etc/passwd notes.txt` are not allowed, or workers are shown to run commands only in bash
- [x] #2 the zsh reading of multi-digit descriptors is checked in a real zsh
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-28 (batch 7 of 12, wave 2): claude sonnet high. After RV-244 (approvals.py). CDR-0010 accepted 2026-11-28. Real zsh: the human installs zsh before this wave; check the multi-digit descriptor reading in it.

2026-11-28 coordinator: moved after RV-245 while zsh is not installed.

2026-11-28 coordinator: still no zsh after RV-245; RV-241 runs first, RV-249 last in the approvals lane.

Launched rv249: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Redirect forms that zsh, dash or busybox sh read differently from bash now escalate; criterion 2 checked in real zsh 5.9. CIR-0173. Follow-ups RV-269 (P1), RV-270 (P2). CDR candidate dismissed (covered by CDR-0010).
<!-- SECTION:FINAL_SUMMARY:END -->
