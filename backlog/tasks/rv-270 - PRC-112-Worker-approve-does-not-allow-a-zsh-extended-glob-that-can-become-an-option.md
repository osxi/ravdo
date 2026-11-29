---
id: RV-270
title: >-
  [PRC-112] Worker approve does not allow a zsh extended glob that can become an
  option
status: Done
assignee:
  - '@rv270'
created_date: '2026-11-29 05:27'
updated_date: '2026-11-29 22:49'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 267000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-249.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `sed -n p ^x` is not allowed, or workers are shown not to run zsh with extendedglob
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
Approved 2026-11-29 (batch 8 of 12, wave 3): claude sonnet high. After RV-258 (approvals.py). Escalate rather than hard-deny. Workers cannot be assumed not to run zsh with extendedglob. Check in real zsh. Extends CDR-0012.

Launched rv270: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
worker approve escalates a glob that zsh (extendedglob, or after a dropped $^, $= or $~) can turn into an option or an outside path. CIR-0184. Follow-ups RV-276 (P0), RV-281 (P2).
<!-- SECTION:FINAL_SUMMARY:END -->
