---
id: RV-182
title: '[PRE-017] Rails preset full tests include system tests'
status: Done
assignee:
  - '@rv182'
created_date: '2026-11-26 04:39'
updated_date: '2026-11-26 20:11'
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
- [x] #1 In a minitest Rails project `ravdo test --full` runs `bin/rails test:all` and `ravdo test` does not run system tests
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Approved 2026-11-26 (batch of 12, wave 4): claude sonnet medium. Human: may run rails new / bundle install in the worktree (asdf ruby 4.0.10) to verify system tests.

Launched rv182: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0123. rails-tool test-full runs rails test:all (minitest) or rspec; rails.toml test_full uses it; verified on a real Rails 8.1 app with rack_test. Existing projects add the line (CHANGELOG). Follow-ups RV-194, RV-195.
<!-- SECTION:FINAL_SUMMARY:END -->
