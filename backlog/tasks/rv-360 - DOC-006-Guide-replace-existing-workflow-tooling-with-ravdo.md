---
id: RV-360
title: '[DOC-006] Guide: replace existing workflow tooling with ravdo'
status: In Progress
assignee:
  - '@rv360'
created_date: '2026-12-23 17:09'
updated_date: '2026-12-23 18:31'
labels:
  - P2
  - size-S
  - lane-docs
milestone: m-10
dependencies: []
priority: medium
type: docs
ordinal: 357000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the first migration of an existing project to ravdo v0.3.1 (RV-27).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 docs/guide.md has a short section: baseline first, map, rehearse, init, records sync, compare, then delete the old tooling in its own commit; when to skip the kickoff; expected board warnings; docs_budget for old records
- [ ] #2 delegation.md no longer says a Codex worker can commit
- [ ] #3 the parity checklist rows match the board
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv360: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
