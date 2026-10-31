---
id: RV-6
title: '[CORE-002] Spelling lint and hotspot budgets'
status: In Progress
assignee:
  - '@rv6'
created_date: '2026-10-30 03:11'
updated_date: '2026-10-31 01:46'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-1
dependencies:
  - RV-1
priority: medium
ordinal: 6000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Port the spelling lint (en-US) and the hotspot line budgets as config-driven `check` steps.

## Why (user value)
Consistent wording and thin hotspot files keep agent-edited code readable.

## Scope
`[project] spelling = "en-US"` enables the lint (word list, file-name check, scan dirs from config); `[hotspots.files]` gives line budgets. Both run as quick steps inside `check` and have their own commands. Port the existing tests, switched to config.

## Out of scope
Other languages' spell lists.

## Verification
Unit tests for matching, exemptions (records, backlog), name checks and the budget messages.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Spelling lint runs inside check only when enabled and reports file:line and the offending word
- [ ] #2 Hotspot budgets fail check with the file, its size and its budget
- [ ] #3 Tests cover both, including the exemptions
<!-- AC:END -->
