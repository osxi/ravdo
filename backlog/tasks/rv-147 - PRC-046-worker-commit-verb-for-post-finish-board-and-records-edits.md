---
id: RV-147
title: '[PRC-046] worker commit verb for post-finish board and records edits'
status: Done
assignee:
  - '@rv148'
created_date: '2026-11-13 01:28'
updated_date: '2026-11-25 03:15'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies:
  - RV-138
priority: medium
type: feature
ordinal: 144000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-141: finish commits close-out, but the CIR, criteria and Done edits come afterwards. Reuse worker_finish.commit_board; lands after RV-138 (worker.py).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 After the coordinator ticks criteria and marks Done, one command commits those board and records edits and leaves the tree clean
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
Claimed 2026-11-24 by coordinator. Provider/model/effort: claude/opus/medium. Carried on branch feat/rv-148-closeout-paths-and-commit-verb with RV-148.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0074. Close-out paths come from the adapters' optional paths capability (CDR-0004, proposed); new worker commit verb. Follow-ups RV-151, RV-152. Reachable: yes.
<!-- SECTION:FINAL_SUMMARY:END -->
