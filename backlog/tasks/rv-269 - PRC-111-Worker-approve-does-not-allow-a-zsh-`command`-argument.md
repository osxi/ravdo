---
id: RV-269
title: '[PRC-111] Worker approve does not allow a zsh `=command` argument'
status: In Progress
assignee:
  - '@rv269'
created_date: '2026-11-29 05:27'
updated_date: '2026-11-29 19:57'
labels:
  - P1
  - size-S
milestone: m-4
dependencies: []
priority: high
type: bug
ordinal: 266000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-249.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git diff --output =ls` is not allowed, or workers are shown not to run zsh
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
Approved 2026-11-29 (batch 8 of 12, wave 1): claude sonnet high. approvals.py: RV-258, RV-270, RV-260 run after it. Escalate rather than hard-deny. Workers cannot be assumed not to run zsh (launch fixes no shell). Cover the whole zsh unquoted =word argument class that RV-249's differential filtered out, not just the criterion line; judging git --output alone (RV-260) does not close it. Check in real zsh.

Launched rv269: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
