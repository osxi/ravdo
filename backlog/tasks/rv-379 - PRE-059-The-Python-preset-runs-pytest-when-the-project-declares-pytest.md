---
id: RV-379
title: '[PRE-059] The Python preset runs pytest when the project declares pytest'
status: In Progress
assignee:
  - '@rv379'
created_date: '2026-12-24T03:15:17Z'
updated_date: '2026-12-24T04:39:52Z'
field_updated_at:
  content: '2026-12-24T04:39:52.839Z'
  status: '2026-12-24T04:39:52.839Z'
  assignee: '2026-12-24T04:39:52.839Z'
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
- [ ] #1 A project that declares pytest only as a dev dependency and has one failing pytest function fails check, and the log names that test
- [ ] #2 Declared but not installed pytest fails with a message that names .ravdo/ravdo setup, and does not fall back to unittest
- [ ] #3 A run that collects zero tests is not reported as "ok test", on Python 3.11 and on the newest
- [ ] #4 A project that uses only unittest behaves as before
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
Batch 16 approved by the human 2026-12-23: provider claude, model sonnet, effort medium, wave 3.

Decided (human, 2026-12-23): a run that collects zero tests exits 0, and the result line names it instead of 'All checks passed.' Use the signal from RV-378.

Python 3.11.18 is installed as python3.11 in the user's ~/.local/bin (real path under ~/.local/share/uv/python). Synthetic local packages only, no network. If the sandbox hides it, say so in the handoff; the coordinator runs that case.

Launched rv379: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->
