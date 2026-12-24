---
id: RV-378
title: '[CORE-101] A check that did nothing is not reported as passed'
status: Done
assignee:
  - '@rv378'
created_date: '2026-12-24T03:15:16Z'
updated_date: '2026-12-24T04:39:32Z'
field_updated_at:
  status: '2026-12-24T04:39:32.706Z'
  assignee: '2026-12-24T03:49:56.363Z'
  content: '2026-12-24T04:39:32.706Z'
  labels: '2026-12-24T04:39:32.706Z'
labels:
  - P1
  - size-M
  - lane-core
  - review-debt
milestone: m-6
dependencies:
  - RV-377
priority: high
type: bug
ordinal: 375000
workflow_history:
  - at: '2026-12-24T03:15:16Z'
    status: To Do
  - at: '2026-12-24T03:49:56Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T04:39:32Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
The result line of `check` names every job that had nothing to run, so `All checks passed.` means what `AGENTS.md` says.

## Why (user value)
Why: user. Two reviewers found this independently. A Node project with no test, lint or format script gets `ok lint`, `ok format_check`, `ok test` and `All checks passed.`, while the log of the `test` job says `no test configured; test skipped`. Reproduced on main at c2bddfe on 2026-12-23 with a synthetic project.

## Scope
RV-98 made the result line name jobs whose `[commands]` entry is empty. A preset always sets the entry, and its wrapper exits 0 on a skip (`node-tool`, `python-tool` and `rails-tool` under `framework/presets/`), which `check` cannot tell from a pass (`framework/lib/ravdo/check.py`, where `verdict` is set).

- Wrappers report "not configured" in a way that `check` can read, and the result line names those jobs. Look at every preset wrapper and at custom check runners (the runner protocol).
- `worker finish` runs `format` and stops on any nonzero exit, so a new exit code must be handled there and in `ravdo format`, `lint` and `test`.
- The worker contract says to repeat `check` until it prints All checks passed. In a project without a linter that line would never appear. Change the contract, the kickoff playbook, the seeded `Make check green` task and `AGENTS.md` (block template included) in the same slice.

Reproduce: in a new repository commit a `package.json` with only a name and a version, run `init . --yes`, then `.ravdo/ravdo check`.

## Out of scope
Failing the check because a project has no tests.

## Verification
Failing test first; the relevant full suites; `check --full` at the merge.

## Decisions
CDR-0034: a custom Node `format` script may pass with a note. Keep the pass, change only the result line, and add a dated update line there. CDR-0033: the two runner calls.

## Open questions
- [x] Does a project with no tests keep exit status 0, with only the result line changed? Yes (human, 2026-12-23): a new install is not red at once.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A Node project whose package.json has only a name and a version prints "Checks passed; not configured: ..." naming format_check, lint and test, and exits 0
- [x] #2 "All checks passed." never appears when a bundled preset wrapper skipped its job; a test covers each preset that can skip
- [x] #3 worker finish completes in a project whose format step is skipped by its wrapper
- [x] #4 The worker contract and AGENTS.md tell a worker which result lines let it hand off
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
Batch 16 approved by the human 2026-12-23: provider claude, model opus, effort high, wave 2.

Design constraint: the wrappers exec the real tool, so its exit status passes straight through. A bare reserved exit code would turn a real tool failure into 'not configured'. Add a test in which the underlying tool itself exits with whatever the signal uses, and check still fails. Also leave room for 'no tests ran' (RV-379), which exits 0 and is named on the result line.

A CDR that follows the decisions already in this task may be written as accepted; anything beyond them is proposed.

Launched rv378: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: check names every job that did nothing on its result line (Checks passed; not configured: ...) and still exits 0; the node, python, rails and godot wrappers report a skip; the worker contract and AGENTS.md say which result lines let a worker hand off. Merge bb1543e. Checked: check --full green at the merge; a test proves that a real tool's exit status still fails. Not verified: real ruff, rubocop, gdlint or npm (stand-ins). The skip line is a public contract: CDR-0048, proposed, waits for the human (review-debt). No CIR needed. Reachable: any new install; an existing project after ravdo upgrade.
<!-- SECTION:FINAL_SUMMARY:END -->
