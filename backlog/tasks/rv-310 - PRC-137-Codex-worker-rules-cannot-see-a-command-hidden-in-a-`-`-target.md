---
id: RV-310
title: '[PRC-137] Codex worker rules cannot see a command hidden in a `>&` target'
status: To Do
assignee: []
created_date: '2026-12-20 23:10'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: spike
ordinal: 307000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-299.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 a decided and recorded answer (rule, sandbox note or accepted risk) for `git log >&'$''(git merge --help)'` running unprompted under the shipped Codex rules
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
