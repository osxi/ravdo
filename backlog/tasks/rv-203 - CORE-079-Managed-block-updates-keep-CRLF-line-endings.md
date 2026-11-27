---
id: RV-203
title: '[CORE-079] Managed block updates keep CRLF line endings'
status: To Do
assignee: []
created_date: '2026-11-27 03:26'
updated_date: '2026-11-27 22:28'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 200000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-187 (read in blocks.upsert, not reproduced).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 refreshing a changed block in a CRLF .gitignore or AGENTS.md leaves every line outside it byte-identical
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
Approved 2026-11-27 (batch of 12, wave 4): claude sonnet medium.
<!-- SECTION:NOTES:END -->
