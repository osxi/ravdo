---
id: RV-196
title: '[PRC-070] Worker approve splits a grep command the way bash does'
status: Done
assignee:
  - '@rv196'
created_date: '2026-11-26 20:28'
updated_date: '2026-11-27 03:42'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 193000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-177.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `grep '<' notes.txt /etc/passwd` is denied
- [x] #2 `grep \> notes.txt /etc/passwd` is denied
- [x] #3 `grep ';' grep /etc/passwd` is denied
- [x] #4 `grep 5 >out /etc/passwd` is denied
- [x] #5 `grep -e\r /etc/passwd` with a real carriage return is denied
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
Approved 2026-11-26 (batch of 12, wave 1): claude sonnet medium. approvals.py: serial with RV-189, RV-197/198, RV-199.

Launched rv196: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0130. worker approve tokenizes like bash: quoted operators are words, a carriage return is word text, descriptors only when unquoted and in range. All five grep cases denied. Follow-up RV-205.
<!-- SECTION:FINAL_SUMMARY:END -->
