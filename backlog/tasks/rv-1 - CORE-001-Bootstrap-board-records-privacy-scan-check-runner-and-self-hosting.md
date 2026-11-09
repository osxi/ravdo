---
id: RV-1
title: >-
  [CORE-001] Bootstrap: board, records, privacy scan, check runner and
  self-hosting
status: Done
assignee: []
created_date: '2026-10-30 03:09'
updated_date: '2026-11-09 03:57'
labels:
  - P0
  - size-L
  - lane-core
milestone: m-0
dependencies: []
priority: high
type: feature
ordinal: 1000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Hand-build the smallest core that lets ravdo run its own board: config, board, records, privacy scan, check runner, pass-through commands, doctor, and self mode.

## Why (user value)
ravdo develops itself (ADR-0004); everything after this task is done through its own board and waves.

## Scope
framework/ravdo, lib/ravdo/{config,board,backlog_create,records,privacy_scan,check,blocks,init,cli}.py, managed block templates, scaffold files, ravdo.toml, tests, the kickoff (vision, charter, ADR-0001..0004, milestones, seeded backlog).

## Out of scope
Install into other projects, upgrade, presets, telemetry, worker scripts, process playbooks (all seeded as tasks).

## Verification
.ravdo/ravdo doctor, ready, records check and check run against the ravdo repo.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ravdo ready, records check and check run against the ravdo repo
- [x] #2 Records, privacy scan and check run against the repo itself
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Model/effort: coordinator (Sonnet 5.5 / Opus 5.5) working directly, no workers. Ported from the source project's tools with generalization (prefix, debt label, root passed in). Tests were ported alongside the code rather than strictly RED first; new tests (blocks, config, check, init) were written after the code. See CIR-0001.
<!-- SECTION:NOTES:END -->
