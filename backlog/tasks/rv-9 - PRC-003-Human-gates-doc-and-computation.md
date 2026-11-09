---
id: RV-9
title: '[PRC-003] Human gates: doc and computation'
status: Done
assignee:
  - '@worker'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-4
dependencies:
  - RV-1
priority: high
type: docs
ordinal: 9000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Write gates.md (generalized from the playtest gates) and make `ready` report when a gate is due.

## Why (user value)
Tests prove rules; only a human proves feel, taste and fit. Gates stop a pile of unchecked work from compounding.

## Scope
Conditions from config: debt (N Done tasks with the debt label), foundation (next slice builds on something no human has tried), fork (a decision waits on how something behaves), new ground (a new mode or flow just became reachable). The doc says how to write the [HU-###] task: exact path from a fresh start for each item, checked in code first.

## Out of scope
Waiving gates automatically (only a human can).

## Verification
Board tests for debt-based due; the doc test from PRC-001 covers keys.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 gates.md exists and uses the configured label and wording
- [x] #2 `ready` shows the debt count and whether a gate is due
- [x] #3 Gate conditions and threshold come from ravdo.toml
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed by coordinator 2026-10-30. Provider claude, model sonnet (standard tier), effort medium.
<!-- SECTION:NOTES:END -->
