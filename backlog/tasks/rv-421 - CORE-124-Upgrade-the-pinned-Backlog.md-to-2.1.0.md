---
id: RV-421
title: '[CORE-124] Upgrade the pinned Backlog.md to 2.1.0'
status: To Do
assignee: []
created_date: '2026-12-27T23:19:02Z'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-11
dependencies: []
priority: medium
type: chore
ordinal: 418000
workflow_history:
  - at: '2026-12-27T23:19:02Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
ravdo pins Backlog.md 2.1.0, and its board commands work with it.

## Why (user value)
The pin is 2.0.5; 2.1.0 came out on 2026-12-26. It brings milestone lanes, faster loading of large boards and fixes to the 1.x upgrade.

## Scope
Move the default `board.backlog_version`, and the tests and docs that name it. Check each breaking change in the 2.1.0 release notes against ravdo:
- Done now also needs every Definition of Done item ticked, or `--force`. `update_status` and the command that `worker finish` prints pass neither, and ravdo's reminder about unticked items only comes after a saved Done.
- `--comment-author` is now `--author`, and JSON output is schema 3. A first search found no use of either in the adapter; confirm it.

Find out whether 2.1.0 changes board files on its first command, as 2.0.5 did, and commit such a change on its own. Write the changelog entry with what a user must do.

## Out of scope
Using the new features (shared milestones, workspace board). Warning about an outdated browser board: its own task.

## Verification
The board conformance suite and a create, edit, Done round trip against the real 2.1.0 in a scratch project, with Definition of Done items ticked and unticked. Open the browser board and look at the card dates.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The default board.backlog_version is 2.1.0 and the board conformance suite passes against the real 2.1.0
- [ ] #2 Marking a task Done through ravdo with unticked Definition of Done items gives a clear message, and what ravdo prints as the next command works
- [ ] #3 Card dates show correctly in the 2.1.0 browser board on this project
- [ ] #4 The changelog names the breaking changes and what a user must do, including any change to board files
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
