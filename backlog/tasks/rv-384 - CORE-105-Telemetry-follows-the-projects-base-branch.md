---
id: RV-384
title: '[CORE-105] Telemetry follows the project''s base branch'
status: In Progress
assignee:
  - '@rv384'
created_date: '2026-12-24T03:15:21Z'
updated_date: '2026-12-24T03:27:20Z'
field_updated_at:
  content: '2026-12-24T03:27:20.279Z'
  status: '2026-12-24T03:27:20.279Z'
  assignee: '2026-12-24T03:27:20.279Z'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: medium
type: bug
ordinal: 381000
workflow_history:
  - at: '2026-12-24T03:15:21Z'
    status: To Do
  - at: '2026-12-24T03:27:20Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Harvest derives outcomes from the branch the project merges to.

## Why (user value)
Why: user. `init` on a `master` repository writes `[policy] base_branch = "master"`, but telemetry reads its own key, default `main` (`framework/lib/ravdo/telemetry/settings.py`). After a merge, `telemetry harvest` derives no outcomes and prints no warning; with `[telemetry] base_branch = "master"` added by hand the same command derives them. `telemetry suggest` leaves out a slice without `accepted`, so such a project gets no evidence. Reproduced on main at c2bddfe on 2026-12-23 with a synthetic project.

## Scope
The default of the telemetry base branch, and a report when git does not know the branch.

Reproduce with a task that already has a telemetry record: harvest refreshes only stored tasks.

## Out of scope
Removing the telemetry key.

## Verification
Failing test first; the relevant full suites; `check --full` at the merge.

## Decisions
RV-96 added the policy key.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 With only [policy] base_branch = "master", harvesting a merged task derives its outcomes
- [ ] #2 An explicit [telemetry] base_branch still wins
- [ ] #3 A base branch that git does not know is reported, not read as an empty history
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Batch 16 approved by the human 2026-12-23: provider claude, model sonnet, effort medium, wave 1.

Launched rv384: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
