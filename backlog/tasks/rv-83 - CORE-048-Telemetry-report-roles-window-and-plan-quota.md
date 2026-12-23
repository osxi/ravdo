---
id: RV-83
title: '[CORE-048] Telemetry report: roles, window and plan quota'
status: Done
assignee:
  - '@rv83'
created_date: '2026-10-31 04:42'
updated_date: '2026-12-23 18:04'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-10
dependencies: []
priority: medium
type: feature
ordinal: 81000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The report answers per role and per window, and shows plan quota alongside cost for providers that report it.

## Why (user value)
Planner sessions no longer blur worker cost, and subscription users see quota used instead of only API-equivalent dollars.

## Scope
Harvest tags each attempt worker or planner (session in the main checkout versus a task worktree). Report takes --since DATE and --role worker|planner|all (default worker), keeps the cost notions apart (CLI estimate, API-equivalent, plan quota used per window), applies a long-context price tier when recorded, and adds a stage cell (check and test time versus model time). Overlaps RV-74 (cost per slice) and RV-30 (duration); build on them, do not duplicate.

## Out of scope
Routing or recommendations (RV-15).

## Verification
Failing tests first with synthetic session logs.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 report --role planner and --role all select attempts by role
- [x] #2 report --since filters by date and rejects a malformed date
- [x] #3 quota used is shown per window and never added to dollars
- [x] #4 telemetry report refuses an unknown option with a usage line and a nonzero exit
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
Reopened 2026-12-23 by the human: the project ravdo came from used the date window, the role filter and plan quota. In scope: those three and refusing unknown options. The long-context price tier and the stage cell stay out.

Launched rv83: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0258. Merged as b4d00da; check --full and hosted CI passed.
<!-- SECTION:FINAL_SUMMARY:END -->
