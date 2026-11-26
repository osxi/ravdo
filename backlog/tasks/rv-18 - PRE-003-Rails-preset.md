---
id: RV-18
title: '[PRE-003] Rails preset'
status: Done
assignee:
  - '@rv18'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-26 17:48'
labels:
  - P2
  - size-M
  - lane-presets
milestone: m-6
dependencies:
  - RV-16
priority: medium
type: feature
ordinal: 18000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A Rails preset: bin/rails test (or rspec when present), rubocop, a Playwright-based screenshot hint, app categories FE/BE/API/DB/UX/OPS/EN/HU.

## Why (user value)
Rails apps are a named target of the project.

## Scope
Detect rspec vs minitest; db preparation note in the project rules; run = bin/dev.

## Out of scope
Deployment.

## Verification
Fixture Rails tree install; commands chosen by detection.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Preset picks rspec or minitest by detection
- [x] #2 Installs on a Rails-shaped fixture with commands wired into check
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
Approved 2026-11-25 (batch of 12, wave 4): claude sonnet medium; after RV-120. Human: Ruby is installed, run it for real (asdf ruby 4.0.10 has no version set here: use ASDF_RUBY_VERSION=4.0.10 or a scratch .tool-versions outside the repo; install rails into the scratch app if missing). Fixture test still required for check.

Launched rv18: provider claude, model sonnet, effort medium.

2026-11-25 coordinator: merged (CHANGELOG conflict resolved by keeping both); check --full green. claude sonnet medium. Real runs on Ruby 4.0.10 / Rails 8.1 (minitest and rspec apps); screenshot not captured (Chromium libs need root, RV-183). Reachable: ravdo init in a Rails app selects the preset. review-debt: CDR-0008 privacy skip.

2026-11-26: the human accepted CDR-0008 (skip stays until RV-186; bundle frozen via RV-185); review-debt removed.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Rails preset with rspec/minitest detection, rubocop, bundle install setup, bin/dev run. CIR-0114; decisions CDR-0008 (proposed). Follow-ups RV-182..184.
<!-- SECTION:FINAL_SUMMARY:END -->
