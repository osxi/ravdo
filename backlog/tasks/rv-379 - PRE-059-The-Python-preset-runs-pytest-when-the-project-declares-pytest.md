---
id: RV-379
title: '[PRE-059] The Python preset runs pytest when the project declares pytest'
status: Done
assignee:
  - '@rv379'
created_date: '2026-12-24T03:15:17Z'
updated_date: '2026-12-24T05:12:21Z'
field_updated_at:
  status: '2026-12-24T05:12:21.843Z'
  assignee: '2026-12-24T04:39:52.839Z'
  content: '2026-12-24T05:12:21.843Z'
labels:
  - P1
  - size-S
  - lane-presets
milestone: m-6
dependencies:
  - RV-378
priority: high
type: bug
ordinal: 376000
workflow_history:
  - at: '2026-12-24T03:15:17Z'
    status: To Do
  - at: '2026-12-24T04:39:52Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T05:12:21Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A project that declares pytest has its pytest tests run by `check`.

## Why (user value)
Why: user. `check` passes while a pytest test fails: with pytest only in `[dependency-groups] dev`, one failing pytest function and one passing `unittest.TestCase`, `ravdo test` reports `Ran 1 test ... OK`. With only pytest-style tests, a healthy project exits 5 (`NO TESTS RAN`) on Python 3.12+ and looks broken. Reproduced on main at c2bddfe on 2026-12-23 with a synthetic project.

## Scope
`has_pytest` in `framework/presets/python/python-tool` looks only for pytest configuration or a `conftest.py`, never at declared dependencies, and falls back to `unittest discover`. Detect a declared pytest in the places `dev_deps.py` already reads: the dev extra, dependency groups, the legacy uv key and `requirements-dev.txt`. Zero collected tests is not a pass.

Not verified: Python 3.11, the supported floor, is documented to exit 0 on zero tests, which would be another false green. Test it.

## Out of scope
Other test runners.

## Verification
Failing test first; the relevant full suites; `check --full` at the merge.

## Decisions
None apply. The way to report "no tests" comes from CORE-101.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A project that declares pytest only as a dev dependency and has one failing pytest function fails check, and the log names that test
- [x] #2 Declared but not installed pytest fails with a message that names .ravdo/ravdo setup, and does not fall back to unittest
- [x] #3 A run that collects zero tests is not reported as "ok test", on Python 3.11 and on the newest
- [x] #4 A project that uses only unittest behaves as before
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
Batch 16 approved by the human 2026-12-23: provider claude, model sonnet, effort medium, wave 3.

Decided (human, 2026-12-23): a run that collects zero tests exits 0, and the result line names it instead of 'All checks passed.' Use the signal from RV-378.

Python 3.11.18 is installed as python3.11 in the user's ~/.local/bin (real path under ~/.local/share/uv/python). Synthetic local packages only, no network. If the sandbox hides it, say so in the handoff; the coordinator runs that case.

Launched rv379: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: the Python preset runs pytest when the project declares it (requirements-dev.txt, the dev extra or group, the legacy uv key); declared but not installed pytest fails and names setup; a run with no tests exits 0 and is named on the result line. Merge 79a072d. Checked: check --full green at the merge; the coordinator ran real pytest 9.2.0 on Python 3.11 and 3.12 and in a real uv project: a failing pytest test fails, zero tests are named, a missing pytest names setup. Hosted Linux 3.11 failed on an unrelated test race, fixed in the next commit. Known limitation: zero tests with [check.time_budget] set still fails check, as before. The version differences of unittest are explained in budget_runner.py, so no CIR. Reachable: a new Python project; an existing one after ravdo upgrade.
<!-- SECTION:FINAL_SUMMARY:END -->
