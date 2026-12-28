---
id: RV-421
title: '[CORE-124] Upgrade the pinned Backlog.md to 2.1.0'
status: Done
assignee:
  - '@claude'
created_date: '2026-12-27T23:19:02Z'
updated_date: '2026-12-28T01:22:58Z'
field_updated_at:
  status: '2026-12-28T01:22:58.681Z'
  assignee: '2026-12-28T01:22:58.174Z'
  content: '2026-12-28T01:22:58.681Z'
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
  - at: '2026-12-28T01:22:58Z'
    from: To Do
    status: In Progress
  - at: '2026-12-28T01:22:58Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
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
- [x] #1 The default board.backlog_version is 2.1.0 and the board conformance suite passes against the real 2.1.0
- [x] #2 Marking a task Done through ravdo with unticked Definition of Done items gives a clear message, and what ravdo prints as the next command works
- [x] #3 Card dates show correctly in the 2.1.0 browser board on this project
- [x] #4 The changelog names the breaking changes and what a user must do, including any change to board files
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
Done by the coordinator on 2026-12-27, without a worker, so there was no handoff to read. The human approved the merge. Against the real 2.1.0: board conformance passed all 24 checks; the first command changed no file of this board; Done with unticked items is refused with the flags to use; --force saves and ravdo warns. No code in ravdo sets Done by itself, and none uses --comment-author or the JSON output.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
The default Backlog.md is 2.1.0. Merged in a2bcf41; check --full passed on the same tree (157 s). The hint for a merged task and the task template now name the Definition of Done. Card dates were read from the 2.1.0 browser board in an offscreen WebKit view: no NaN. Not verified: upgrading a 1.x board straight to 2.1.0. Users get it with the next release. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
