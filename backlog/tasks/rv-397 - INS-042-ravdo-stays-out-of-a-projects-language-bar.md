---
id: RV-397
title: '[INS-042] ravdo stays out of a project''s language bar'
status: Done
assignee:
  - '@rv397'
created_date: '2026-12-24T15:19:46Z'
updated_date: '2026-12-24T16:08:54Z'
field_updated_at:
  status: '2026-12-24T16:08:54.988Z'
  assignee: '2026-12-24T15:20:38.363Z'
  content: '2026-12-24T16:08:54.988Z'
labels:
  - P1
  - size-S
  - lane-install
milestone: m-3
dependencies: []
priority: high
type: feature
ordinal: 394000
workflow_history:
  - at: '2026-12-24T15:19:46Z'
    status: To Do
  - at: '2026-12-24T15:20:38Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T16:08:54Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. GitHub counts ravdo's files in a project's language statistics. `linguist-vendored` leaves them out and still shows them in diffs. Not `linguist-generated`: it folds the diffs too, and `check` does not report an edited framework file, so a changed one could pass a review unseen.

Five tests expect the old block and change with it (`test_gitattributes`, `test_pinned_project`, `test_upgrade`); the fast suite skips them.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The managed .gitattributes block has `/.ravdo/** linguist-vendored`, with a committed and with a pinned framework
- [x] #2 The line does not depend on `[project] changelog`; with an empty changelog setting the block keeps it
- [x] #3 Self mode, where .ravdo is a link, does not get the line
- [x] #4 An existing project gets it at its next upgrade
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
Launched rv397: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
ravdo's managed .gitattributes block marks /.ravdo/ as linguist-vendored, so GitHub should leave it out of the language bar and still show its diffs. The line does not depend on [project] changelog; self mode does not get it. Checked by the coordinator with git check-attr on a fresh install, a linked and pinned project, and a v0.5.0 project after an upgrade. check --full green at the merge. Not verified: GitHub's own language bar. No CIR. Users get it with the next release.
<!-- SECTION:FINAL_SUMMARY:END -->
