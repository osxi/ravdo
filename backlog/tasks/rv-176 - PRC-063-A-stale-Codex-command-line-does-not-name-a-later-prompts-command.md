---
id: RV-176
title: '[PRC-063] A stale Codex command line does not name a later prompt''s command'
status: In Progress
assignee:
  - '@rv176'
created_date: '2026-11-26 03:49'
updated_date: '2026-11-26 20:38'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 173000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a pane with an old `$` command line above a live non-command prompt parses with no command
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
Approved 2026-11-26 (batch of 12, wave 4): claude sonnet medium. Runs after RV-175 (same approvals.py).

Launched rv176: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
