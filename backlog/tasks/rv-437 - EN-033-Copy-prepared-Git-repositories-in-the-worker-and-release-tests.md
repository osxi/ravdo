---
id: RV-437
title: '[EN-033] Copy prepared Git repositories in the worker and release tests'
status: To Do
assignee: []
created_date: '2026-12-29T16:06:40Z'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-1
dependencies:
  - RV-428
  - RV-431
priority: medium
type: chore
ordinal: 434000
workflow_history:
  - at: '2026-12-29T16:06:41Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Worker, two-repository and old-release tests start from a copied repository and do not build the same one with Git for every test.

## Why
git is the largest class of processes: 82,314 in the full profile (256 CPU s) and 31,623 in the fast one (94 CPU s). In the fast profile `git init`, `add`, `commit` and `config` make 6,202 processes and 22.6 CPU s; the framework's own commits are part of that. The fast modules that start the most git are test_worker_two_repositories (3,695), test_worker_finish (3,581), test_worker_shared_finish (2,085) and its conflicts module (1,821).

## Evidence
`support.template` (RV-337) and the shared-finish project already copy a prepared directory. `build` in `test_worker_two_repositories.py` does not, and `OldReleasesTest.setUp` commits two old releases and pins the project for each of four tests (25 CPU s in the full profile). Not prototyped, so the saving is unknown.

## Scope
Use `support.template` where tests build equal repositories. Remotes, worktrees and stored absolute paths must point into the copy. Commits keep fixed names and dates.

Out of scope: git calls made by the framework (43,506 of the full run's calls in the call-origin profile). `test_shared_main_off` pins them for RV-410, and `worker_state` belongs to the sandbox boundary. A change there needs its own decision.

## Measurement
The coordinator measures on an idle machine with one job and the report of EN-023: processes per module, before and after.

## Records
RV-337, RV-410, CDR-0044, ADR-0009.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Measured alone with one job, test_worker_two_repositories, test_worker_finish and test_framework_versions together start at least 20% fewer processes, or the handoff shows what the rest is and why it stays
- [ ] #2 A test fails when a copied repository, its remote, its worktrees or its configuration names a path outside the copy
- [ ] #3 A test that changes its copy does not change the template, shown by a test
- [ ] #4 Line and branch coverage of framework/ is not below the EN-023 baseline, compared with `test --full --coverage --coverage-base`
- [ ] #5 No test moves to the full-only tier, no suite limit is raised, and no result is cached or skipped
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
