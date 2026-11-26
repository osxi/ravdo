---
id: RV-175
title: '[PRC-062] Worker approve once does not answer an unrecognized prompt unjudged'
status: In Progress
assignee:
  - '@rv175'
created_date: '2026-11-26 03:49'
updated_date: '2026-11-26 20:28'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 172000
---

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `--once` on a prompt with no parsed command is refused or needs a second explicit flag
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
Approved 2026-11-26 (batch of 12, wave 3): claude sonnet medium. Human: --once on a prompt with no parsed command is refused outright (no second flag).

Launched rv175: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
