---
id: RV-49
title: '[CORE-021] Seam audit: one adapter contract for every swappable part'
status: Done
assignee:
  - '@rv49'
created_date: '2026-10-31 00:47'
updated_date: '2026-11-09 03:58'
labels:
  - P0
  - size-L
  - lane-core
milestone: m-9
dependencies: []
priority: high
type: feature
ordinal: 49000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Make 'everything with a different backend is pluggable' a checked rule, not an intention.

## Scope
Inventory every seam: board, records store, telemetry store, check runner, test/format commands, worker launcher and monitor (Herdr, plain git worktrees, tmux), notifier, presets, release/publish step. For each: interface, bundled default, bring-your-own path, conformance test. Write an ADR for the shared contract (capabilities, JSON verbs, versioning, errors) building on ADR-0005 and ADR-0006, and one follow-up task per gap. Add a doctor check listing active backends.

## Out of scope
Implementing the gaps (follow-ups).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ADR accepted that defines the common adapter contract
- [x] #2 Inventory table in docs lists each seam with default, BYO path and conformance status
- [x] #3 One follow-up task per gap, each with acceptance criteria and a milestone; doctor shows active backends
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Implemented seam inventory in framework/docs/process/adapters.md with defaults, current BYO paths, proposed profile verbs, conformance status and one follow-up per gap (RV-59 through RV-68, all m-9). Added doctor backend summary and three regression tests; RED captured (3 failures), then test --full passed all 166 tests. ADR-0007 is proposed: framework/templates/adr.md explicitly reserves acceptance for a human, so AC1 remains unchecked pending human acceptance. No missing adapters implemented. Final verification and CIR draft are in reports/rv-49-handoff.md.

ADR-0007 accepted by the human on 2026-10-30; no changes requested.
<!-- SECTION:NOTES:END -->
