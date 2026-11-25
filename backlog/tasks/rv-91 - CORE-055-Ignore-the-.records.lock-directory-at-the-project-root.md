---
id: RV-91
title: '[CORE-055] Ignore the .records.lock directory at the project root'
status: Done
assignee:
  - '@rv91'
created_date: '2026-10-31 05:19'
updated_date: '2026-11-25 03:19'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: low
type: chore
ordinal: 89000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-60 (CIR-0016).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 .records.lock is in the managed .gitignore block or lives under reports/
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
Launched rv91: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0076. The managed .gitignore block ignores /.records.lock/; install and upgrade carry it. Reachable: yes.
<!-- SECTION:FINAL_SUMMARY:END -->

## Open questions

- [x] Ignore .records.lock in the managed .gitignore block or move it under reports/? Managed .gitignore block (human 2026-11-24).
