---
id: RV-431
title: '[EN-027] Test install and upgrade refusals without a complete upgrade'
status: In Progress
assignee:
  - '@rv431'
created_date: '2026-12-29T16:01:19Z'
updated_date: '2026-12-29T20:44:45Z'
field_updated_at:
  content: '2026-12-29T20:44:45.803Z'
  status: '2026-12-29T20:44:45.803Z'
  assignee: '2026-12-29T20:44:45.803Z'
labels:
  - P1
  - size-L
  - lane-install
milestone: m-1
dependencies:
  - RV-427
priority: high
type: chore
ordinal: 428000
workflow_history:
  - at: '2026-12-29T16:01:19Z'
    status: To Do
  - at: '2026-12-29T20:44:45Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Assertions about a refusal, a plan or a message run at the layer that decides them; the hand-over to the target release, signals and restores keep real commands.

## Why
Five modules use about 404 of 1464 CPU s in the full profile: upgrade 122, framework switch 93, install 71, pinned project 60, framework versions 58. `ravdo upgrade` costs 1.1 CPU s with its children and runs 108 times, `init` 0.7 and runs 158 times. `test_upgrade` alone takes 124 s, more than the 120 s goal for the whole suite, so it must be split whatever else is done.

## Evidence
Candidates from the profile (CPU s): what `workflow external` refuses 11.0, the pinned-upgrade refusals 4 to 5 each, the dirty-tree and edited-file refusals, `--check` output, the tag and source messages, the agent-file sets of `init` (2.4 to 2.9 each). Not candidates: interrupted and failed upgrades, signals to either side, hooks, old releases, the round trips. No prototype exists, so the saving is unknown.

## Scope
First a table in the handoff: each test of the five modules, what it proves, and "real command" or the function that decides it. Then move the assertions, keep one real command per kind of refusal for exit code and stderr, build shared starting states once per module, and split `test_upgrade`. Shared helpers go into a module of this family: `tests/support.py` belongs to EN-024, which may run at the same time.

## Measurement
The coordinator measures before and after on an idle machine with the report of EN-023; timings taken while other workers run do not count. Judge by process counts and by the CPU of the modules named here, never by a single wall time.

## Records
CDR-0055, CDR-0053, ADR-0009, ADR-0011, RV-337.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The handoff has the table, and every moved assertion names the real-command test that still covers its path from end to end
- [ ] #2 Interruption, signal, hook, restore and old-release tests still run real commands
- [ ] #3 Seeded bugs are listed in the handoff and fail both the old and the new version of the tests: one per moved refusal, where the refusal is dropped from the function, and one where the command ignores the refusal
- [ ] #4 No module of the family takes more than 60 s in a full run with 4 jobs
- [ ] #5 Measured alone with one job on an idle machine, the five modules start at least 20% fewer processes than in the baseline, or the handoff shows from the table why they cannot
- [ ] #6 Line and branch coverage of framework/ is not below the EN-023 baseline, compared with `test --full --coverage --coverage-base`
- [ ] #7 No test moves to the full-only tier, no suite limit is raised, and no result is cached or skipped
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
Approved by the human on 2026-12-29: provider claude, model opus, effort medium. The full suite limit stays 420 s; a full check that fails on that limit alone may be merged by hand until the review after wave 3.

Launched rv431: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
