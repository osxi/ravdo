---
id: RV-303
title: '[PRC-134] Codex worker rules prompt before git commit hook skipping'
status: To Do
assignee: []
created_date: '2026-12-16 18:55'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: bug
ordinal: 300000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-284.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `codex execpolicy check` with the shipped rules does not allow `git commit --no-verify -m x` or `git commit -n -m x`, or the docs state which spellings it cannot match
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
