---
id: RV-306
title: '[PRC-136] Shipped worker settings prompt before a bare git commit'
status: In Progress
assignee:
  - '@rv306'
created_date: '2026-12-20 22:40'
updated_date: '2026-12-21 00:09'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 303000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-285.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git commit` and `git commit -a` prompt in a live Claude worker and are not allowed by `codex execpolicy check`, or the docs state why they cannot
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
Approved by the human 2026-12-20 (interactive) as batch 11, wave 3, settings lane: claude sonnet medium.

Launched rv306: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
