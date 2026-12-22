---
id: RV-83
title: '[CORE-048] Telemetry report: roles, window and plan quota'
status: Done
assignee: []
created_date: '2026-10-31 04:42'
updated_date: '2026-12-22 17:06'
labels:
  - P3
  - size-M
  - lane-core
milestone: m-5
dependencies: []
priority: low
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
- [ ] #1 report --role planner and --role all select attempts by role
- [ ] #2 report --since filters by date and rejects a malformed date
- [ ] #3 quota used is shown per window and never added to dollars
- [ ] #4 a long-context tier changes the API-equivalent estimate only for attempts that exceeded it
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Pruned 2026-12-22 in RV-336 (plan approved by the human). Won't do: speculative, no user has asked for it. Reopen with a real use.
<!-- SECTION:FINAL_SUMMARY:END -->
