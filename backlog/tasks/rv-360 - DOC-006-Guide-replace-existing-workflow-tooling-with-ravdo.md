---
id: RV-360
title: '[DOC-006] Guide: replace existing workflow tooling with ravdo'
status: Done
assignee:
  - '@rv360'
created_date: '2026-12-23T17:09:00Z'
updated_date: '2026-12-23T19:53:05Z'
field_updated_at:
  status: '2026-12-23T19:53:05.218Z'
  content: '2026-12-23T19:53:05.219Z'
labels:
  - P2
  - size-S
  - lane-docs
milestone: m-10
dependencies: []
priority: medium
type: docs
ordinal: 357000
workflow_history:
  - at: '2026-12-23T19:53:05Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
From the first migration of an existing project to ravdo v0.3.1 (RV-27).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 docs/guide.md has a short section: baseline first, map, rehearse, init, records sync, compare, then delete the old tooling in its own commit; when to skip the kickoff; expected board warnings; docs_budget for old records
- [x] #2 delegation.md no longer says a Codex worker can commit
- [x] #3 the parity checklist rows match the board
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
Launched rv360: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The guide says how to replace existing tooling, delegation.md no longer says Codex can commit, and the parity rows match the board. Merge a9560f3; full check and CI green. Not verified: the migration steps end to end.
<!-- SECTION:FINAL_SUMMARY:END -->
