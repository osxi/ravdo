---
id: RV-316
title: '[PRC-141] Worker approve knows more long git commit options that take no value'
status: To Do
assignee: []
created_date: '2026-12-21 00:08'
labels:
  - P3
  - size-S
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 313000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-305.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `git commit --allow-empty-message -m /x` and `--no-status -m /x` are allowed while `--author -m /etc/x` still denies
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
