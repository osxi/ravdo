---
id: RV-30
title: >-
  [CORE-010] Telemetry: split attempt time into model, check/test, other tools
  and idle
status: In Progress
assignee:
  - '@rv30'
created_date: '2026-10-30 20:24'
updated_date: '2026-11-25 03:56'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-5
dependencies:
  - RV-12
priority: medium
type: feature
ordinal: 30000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Port the time split from the source project: pair Claude and Codex tool calls by id from transcript timestamps, take command_run intervals from the timed check/test runs, and report per attempt model (residual), check/test, other tools and idle after the handoff, plus active_s where the provider logs an API duration. Today duration_s is first-to-last timestamp, so idle workers that keep logging inflate it (RV-7 and RV-12 each showed ~54 min for 1-3 min of work). Handle overlapping calls, missing results and resumed conversations; backfill on re-harvest; synthetic fixtures only.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Duration excludes idle gaps; a fixture with a long idle tail shows the active time
- [ ] #2 Existing records are recomputed on the next harvest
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
Claimed 2026-11-24: claude opus medium.

Launched rv30: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
