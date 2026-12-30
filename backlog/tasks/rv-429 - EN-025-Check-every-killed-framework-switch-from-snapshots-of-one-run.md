---
id: RV-429
title: '[EN-025] Check every killed framework switch from snapshots of one run'
status: In Progress
assignee:
  - '@rv429'
created_date: '2026-12-29T16:01:17Z'
updated_date: '2026-12-30T02:25:33Z'
field_updated_at:
  status: '2026-12-30T02:25:33.386Z'
  assignee: '2026-12-30T02:25:33.386Z'
  content: '2026-12-30T02:25:33.386Z'
labels:
  - P2
  - size-S
  - lane-install
milestone: m-1
dependencies:
  - RV-428
priority: medium
type: chore
ordinal: 426000
workflow_history:
  - at: '2026-12-29T16:01:17Z'
    status: To Do
  - at: '2026-12-30T02:25:33Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`framework pin` and `framework commit` are still checked after a kill at each step, without starting the switch again for each step.

## Why
The two `every_step` tests use 23.5 CPU s each in the base profile. For step N they run the switch from the start and kill it at N, then finish and undo it.

## Scope
Take the state on disk at each step of one run and do the finish and the undo from each state. The state must be what SIGKILL leaves: no `finally`, `except` or exit handler of the switch has run, and no child process is still writing. Keep at least one real SIGKILL for each direction, before and after the commit. Not prototyped: stop and report if the saving is below the criterion.

## Measurement
The coordinator measures before and after on an idle machine with the report of EN-023; timings taken while other workers run do not count. Judge by process counts and by the CPU of the modules named here, never by a single wall time.

## Records
CDR-0055, ADR-0011.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 For every step of both directions the switch is finished and undone from the state at that step, and stops before and after the commit are both seen
- [ ] #2 At least one real SIGKILL per direction, before and after the commit, gives the same files as the snapshot of that step
- [ ] #3 Seeded bugs are listed in the handoff and fail both the old and the new version of the tests: the switch marker is removed too early, and the undo leaves one new file
- [ ] #4 The two tests together use at most 60% of their baseline CPU
- [ ] #5 Line and branch coverage of framework/ is not below the EN-023 baseline, compared with `test --full --coverage --coverage-base`
- [ ] #6 No test moves to the full-only tier, no suite limit is raised, and no result is cached or skipped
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
Launched rv429: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->
