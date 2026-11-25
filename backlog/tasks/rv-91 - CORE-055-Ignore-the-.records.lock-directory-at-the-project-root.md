---
id: RV-91
title: '[CORE-055] Ignore the .records.lock directory at the project root'
status: In Progress
assignee:
  - '@rv91'
created_date: '2026-10-31 05:19'
updated_date: '2026-11-25 02:57'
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
- [ ] #1 .records.lock is in the managed .gitignore block or lives under reports/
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
Launched rv91: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Open questions

- [x] Ignore .records.lock in the managed .gitignore block or move it under reports/? Managed .gitignore block (human 2026-11-24).
