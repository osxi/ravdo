---
id: RV-82
title: '[CORE-047] Telemetry derived outcomes and the remaining outcome signals'
status: To Do
assignee: []
created_date: '2026-10-31 04:42'
updated_date: '2026-11-22 00:26'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-5
dependencies: []
priority: medium
type: feature
ordinal: 80000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Outcomes that git can answer are derived at harvest time, and the manual signals match the source workflow.

## Why (user value)
First-pass acceptance and regressions stop depending on the coordinator remembering to record them.

## Scope
Add handoff_complete, merged (commit id) and human_intervention to the signals. Outcome takes --attempt, --note and --jobs (failed job names, only with check_full fail); records carry a source of auto or coordinator and the latest record per task and signal wins. Harvest derives merged, post-merge fixes referencing the task (regression) and the subsystems and hotspot count of the merge from git, storing counts and labels only, never paths. A manual record is never overwritten by a derived one.

## Out of scope
Report changes (CORE-048).

## Verification
Failing tests first on a scratch git repo with synthetic merges.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 outcome accepts the three new signals and validates each value
- [ ] #2 harvest derives merged and a post-merge fix count from a synthetic git history
- [ ] #3 derived records never store file paths and never replace a coordinator record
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
Decided 2026-11-12: accepted values become first_pass|after_rework|rejected (RV-144 folded in; keep reading legacy true/false records as first_pass/rejected).

From RV-123: telemetry coordinator writes accepted=true with source coordinator; map it with the legacy values, and treat source coordinator like manual (never replaced by a derived record).

Backfill when the values land: RV-138 accepted = after_rework (1 correction).
<!-- SECTION:NOTES:END -->
