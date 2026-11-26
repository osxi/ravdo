---
id: RV-182
title: '[PRE-017] Rails preset full tests include system tests'
status: In Progress
assignee:
  - '@rv182'
created_date: '2026-11-26 04:39'
updated_date: '2026-11-26 19:57'
labels:
  - P3
  - size-S
milestone: m-6
dependencies: []
priority: low
type: feature
ordinal: 179000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-18.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 In a minitest Rails project `ravdo test --full` runs `bin/rails test:all` and `ravdo test` does not run system tests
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
Approved 2026-11-26 (batch of 12, wave 4): claude sonnet medium. Human: may run rails new / bundle install in the worktree (asdf ruby 4.0.10) to verify system tests.

Launched rv182: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
