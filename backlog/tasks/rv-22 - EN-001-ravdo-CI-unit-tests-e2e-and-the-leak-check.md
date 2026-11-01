---
id: RV-22
title: '[EN-001] ravdo CI: unit tests, e2e and the leak check'
status: In Progress
assignee:
  - '@rv22'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-01 17:53'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-7
dependencies:
  - RV-2
priority: high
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
- [ ] #1 ci.yml runs the unit tests on Python 3.11 and the newest
- [ ] #2 The leak check reads its patterns from the untracked leak-patterns.local.txt, runs inside `ravdo check`, fails on a seeded leak and skips cleanly when the file is absent
- [ ] #3 The patterns file is never tracked and no pattern word appears in any tracked file or commit
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed 2026-11-01 by coordinator. Provider/model/effort: codex/gpt-6.1-sol/medium.
<!-- SECTION:NOTES:END -->
