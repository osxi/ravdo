---
id: RV-205
title: >-
  [PRC-075] Retire the quoted-glob guards that bash-like splitting makes
  unnecessary
status: Done
assignee:
  - '@rv205'
created_date: '2026-11-27 03:42'
updated_date: '2026-11-28 00:39'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: chore
ordinal: 202000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-196: RV-177's guards in live_globs may now be unnecessary.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 grep -e ";" -e "/home/[x]" notes.txt is allowed
- [ ] #2 a differential against bash finds no outside file read on a newly allowed line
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
Approved 2026-11-27 (batch of 12, wave 2): claude sonnet high. After RV-210 (approvals.py). If the differential is unclear, keep the guard (escalate).

Launched rv205: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0146 (docs/records/cir/0146-rv-205-trust-a-quoted-grep-glob-beside-a-quoted-operator-or-carriage-return.md). Follow-ups: RV-230 RV-231 RV-232 .
<!-- SECTION:FINAL_SUMMARY:END -->
