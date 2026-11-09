---
id: RV-22
title: '[EN-001] ravdo CI: unit tests, e2e and the leak check'
status: Done
assignee:
  - '@rv22'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-7
dependencies:
  - RV-2
priority: high
type: chore
ordinal: 22000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A GitHub Actions workflow for ravdo, and a leak check that fails when source-project content slips into the repo.

## Why (user value)
The project is meant to be shared; a stray project name in a doc is an embarrassing bug.

## Scope
Workflow: Python 3.11-3.14, `python3 -m unittest discover -s tests`, e2e, privacy scan. Leak check (a check job): the identifying words of the project ravdo was extracted from are NEVER written in this repo, so the patterns live in an untracked local file (`leak-patterns.local.txt`, one regex per line, ignored by git through `*.local.*`) and the check fails when any tracked file matches one. When the file is absent (CI, other contributors) the check reports that it is skipped. Docs and tests use synthetic names only. Stack names in presets are fine.

## Out of scope
Publishing to GitHub (the human does that).

## Verification
Run the workflow commands locally; seed a leak and see the check fail.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ci.yml runs the unit tests on Python 3.11 and the newest
- [x] #2 The leak check reads its patterns from the untracked leak-patterns.local.txt, runs inside `ravdo check`, fails on a seeded leak and skips cleanly when the file is absent
- [ ] #3 The patterns file is never tracked and no pattern word appears in any tracked file or commit
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed 2026-11-01 by coordinator. Provider/model/effort: codex/gpt-6.1-sol/medium.

The history-clean rule: no source-project identifying word may be committed, including in task text, records and this check's own configuration. Scan commit messages and paths as well as files (`git log --all`).

Implemented a Python 3.11-3.14 Actions matrix running the full check (unittest discovery including installation e2e, privacy scan and leak job). Synthetic RED/GREEN coverage exercises tracked files, staged blobs, paths, all-ref history, invalid patterns and absent-file skipping. Real identifying patterns are unavailable in this worktree, so the actual source-identifier history audit remains unverified; criterion 3 stays open. No patterns file is tracked or introduced by this slice.

Verification: full test passed (345 tests before the last two regressions); final workflow command check --full --jobs 4 passed with 347 tests and result All checks passed. (123s). The final targeted leak suite passed all 14 tests. Local Python is 3.14; other matrix runtimes and GitHub execution remain unverified. The actual leak job explicitly skips because private patterns are absent.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged. CI matrix and leak gate built and tested with synthetic patterns. Criterion 3 (real audit) moved to RV-102 (human). See CIR-0019.
<!-- SECTION:FINAL_SUMMARY:END -->
