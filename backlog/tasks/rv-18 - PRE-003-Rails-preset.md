---
id: RV-18
title: '[PRE-003] Rails preset'
status: In Progress
assignee:
  - '@rv18'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-26 04:14'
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
- [ ] #1 Preset picks rspec or minitest by detection
- [ ] #2 Installs on a Rails-shaped fixture with commands wired into check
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
Approved 2026-11-25 (batch of 12, wave 4): claude sonnet medium; after RV-120. Human: Ruby is installed, run it for real (asdf ruby 4.0.10 has no version set here: use ASDF_RUBY_VERSION=4.0.10 or a scratch .tool-versions outside the repo; install rails into the scratch app if missing). Fixture test still required for check.

Launched rv18: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
