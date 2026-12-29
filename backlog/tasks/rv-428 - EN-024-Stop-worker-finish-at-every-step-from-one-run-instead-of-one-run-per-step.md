---
id: RV-428
title: >-
  [EN-024] Stop worker finish at every step from one run instead of one run per
  step
status: In Progress
assignee:
  - '@rv428'
created_date: '2026-12-29T16:01:16Z'
updated_date: '2026-12-29T20:44:33Z'
field_updated_at:
  content: '2026-12-29T20:44:33.661Z'
  status: '2026-12-29T20:44:33.661Z'
  assignee: '2026-12-29T20:44:33.661Z'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-1
dependencies:
  - RV-427
priority: high
type: chore
ordinal: 425000
workflow_history:
  - at: '2026-12-29T16:01:16Z'
    status: To Do
  - at: '2026-12-29T20:44:33Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The tests that stop `worker finish` before each step keep every stop and lose the replay of all earlier steps.

## Why
They build a project and replay the run up to step N for every N. Base profile: two-repositories stops 39.9 CPU s, shared-finish even 20.2 and odd 17.7: about 78 CPU s in three tests, and one of them is among the longest in the suite.

## Evidence
A prototype copies the project at each stop, forks, ends the child there and lets it verify the second run, while the parent goes on. Alone on an idle machine the two-repositories test went from 20.8 to 5.4 CPU s. With the savings of EN-026, EN-029, EN-030 and EN-031 in the same prototype, the full suite went from 1499 to 1367 CPU s, from 419.2 to 370.4 s and from 102,651 to 89,533 processes; the fast tier did not change measurably.

The first version of the prototype missed a seeded bug that the old test catches: after the stop, `finally` blocks still cleaned up, which a dead process never does. Every counted step after the stop must raise again. After that fix three seeded bugs failed both versions: a finish record that is never read again, a leftover temporary worktree that is not removed, and a commit note added twice.

## Scope
`tests/support.py`, `tests/test_worker_two_repositories*.py`, `tests/test_worker_shared_finish*stops.py`. Skip only stops before steps that read, as the shared-finish tests already do, and say why in a docstring. A failure names its step. This task owns `tests/support.py` while it runs beside EN-027.

## Measurement
The coordinator measures before and after on an idle machine with the report of EN-023; timings taken while other workers run do not count. Judge by process counts and by the CPU of the modules named here, never by a single wall time.

## Records
CDR-0049, ADR-0009, ADR-0012, RV-372, RV-410.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Every step that changes something is still stopped before once, and the test fails when the number of steps seen drops
- [ ] #2 After the stop no cleanup of the stopped run takes effect, shown by a seeded bug that leaves the temporary worktree behind
- [ ] #3 Seeded bugs are listed in the handoff and fail both the old and the new version of the tests: the finish record is never read again, the leftover temporary worktree is not removed, the commit note is added twice, and one bug in the order of the two pushes
- [ ] #4 The three tests together use at most half of their baseline CPU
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
Approved by the human on 2026-12-29: provider claude, model opus, effort high. The full suite limit stays 420 s; a full check that fails on that limit alone may be merged by hand until the review after wave 3.

Launched rv428: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->
