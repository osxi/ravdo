---
id: RV-429
title: '[EN-025] Check every killed framework switch from snapshots of one run'
status: Done
assignee:
  - '@rv429'
created_date: '2026-12-29T16:01:17Z'
updated_date: '2026-12-30T05:18:09Z'
field_updated_at:
  status: '2026-12-30T05:18:09.114Z'
  assignee: '2026-12-30T02:25:33.386Z'
  content: '2026-12-30T05:18:09.114Z'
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
  - at: '2026-12-30T05:18:09Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5, 6], dod: [1, 2, 3, 4, 5]}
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
- [x] #1 For every step of both directions the switch is finished and undone from the state at that step, and stops before and after the commit are both seen
- [x] #2 At least one real SIGKILL per direction, before and after the commit, gives the same files as the snapshot of that step
- [x] #3 Seeded bugs are listed in the handoff and fail both the old and the new version of the tests: the switch marker is removed too early, and the undo leaves one new file
- [x] #4 The two tests together use at most 60% of their baseline CPU
- [x] #5 Line and branch coverage of framework/ is not below the EN-023 baseline, compared with `test --full --coverage --coverage-base`
- [x] #6 No test moves to the full-only tier, no suite limit is raised, and no result is cached or skipped
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Launched rv429: provider claude, model opus, effort high.

Coverage: the task's own run and the run on the merged main (15,382 of 16,123 lines, 5,066 of 5,500 branches; baseline 15,334 of 16,075 and 5,063 of 5,496) are lower only at spots that vary between runs without this change: the second-signal branch of install.py and settings.py line 130, whose cause was not found.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
framework pin and commit run once; before each step two forks finish and undo the switch from a copy of that state. Four real kills, before and after the commit in both directions, must leave the same files as the state of their step. One job, idle: the two tests went from 28.8 to 14.1 CPU s (49%, goal 60%). The four seeded bugs and two more by the coordinator, a library file missing only during the early steps, are caught by old and new. Known limitation: outside the four real kills the second command runs with ravdo's modules already loaded; a missing file still fails because the files are compared. Merged in 3706c6a; check --full passed (test job 339 s) and hosted CI passed on Ubuntu and macOS. Only tests changed. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
