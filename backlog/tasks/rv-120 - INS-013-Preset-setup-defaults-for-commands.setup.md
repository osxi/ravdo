---
id: RV-120
title: '[INS-013] Preset setup defaults for [commands].setup'
status: In Progress
assignee:
  - '@rv120'
created_date: '2026-11-08 18:13'
updated_date: '2026-11-26 03:27'
labels:
  - P3
  - size-S
  - lane-presets
milestone: m-3
dependencies: []
priority: low
type: feature
ordinal: 118000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Stack presets offer a default [commands].setup so a new project gets ravdo setup without hand-writing it.

## Scope
Per preset (for example python-cli: install requirements-dev.txt; node stacks: the package manager install). Core stays tool-agnostic; the default is data in the preset. Follows RV-119, which added the setup command and left presets out of scope.

## Out of scope
Running setup automatically from other commands; virtualenv management.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A bundled preset with a known stack writes a setup command into the generated ravdo.toml, and ravdo setup runs it in a fresh project
- [ ] #2 A stack without a sensible default leaves setup unset, and ravdo setup still fails clearly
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
Approved 2026-11-25 (batch of 12, wave 1): claude sonnet medium.

Launched rv120: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
