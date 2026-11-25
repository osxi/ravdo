---
id: RV-82
title: '[CORE-047] Telemetry derived outcomes and the remaining outcome signals'
status: Done
assignee:
  - '@rv82'
created_date: '2026-10-31 04:42'
updated_date: '2026-11-25 04:54'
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
- [x] #1 outcome accepts the three new signals and validates each value
- [x] #2 harvest derives merged and a post-merge fix count from a synthetic git history
- [x] #3 derived records never store file paths and never replace a coordinator record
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
Claimed 2026-11-24: claude opus medium.

Launched rv82: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0082 (docs/records/cir/0082-telemetry-derives-merged-post-merge-fixes-and-merge-shape-from-git.md). Follow-up RV-160.
<!-- SECTION:FINAL_SUMMARY:END -->
