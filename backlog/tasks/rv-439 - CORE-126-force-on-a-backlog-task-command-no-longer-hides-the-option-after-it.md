---
id: RV-439
title: >-
  [CORE-126] --force on a backlog task command no longer hides the option after
  it
status: Done
assignee:
  - '@coordinator'
created_date: '2027-01-02T00:29:31Z'
updated_date: '2027-01-02T00:47:06Z'
field_updated_at:
  status: '2027-01-02T00:47:06.161Z'
  assignee: '2027-01-02T00:41:15.647Z'
  content: '2027-01-02T00:47:06.161Z'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-11
dependencies: []
priority: low
type: bug
ordinal: 436000
workflow_history:
  - at: '2027-01-02T00:29:31Z'
    status: To Do
  - at: '2027-01-02T00:41:15Z'
    from: To Do
    status: In Progress
  - at: '2027-01-02T00:47:06Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
`ravdo backlog task edit` and `task create` read the options after `--force` as Backlog.md does.

## Why (user value)
Why: user. `options` in `task_fields.py` does not know that `--force` takes no value, so it takes the next word as its value. Found on 2026-12-31; Backlog.md itself gets the right arguments and saves the edit. Three effects, each reproduced in the parser on 2027-01-01:
- `edit RV-1 --force -s Done`: the status is not seen, so the Definition of Done and telemetry reminders are left out without a word. `--force` is the option for closing a task with unchecked items, so this is when they matter.
- `edit RV-1 -s Done --force -l P3,x`: the reminders come, and then `task P3,x was not found for the Done reminders`.
- `create ... --force -l P0`: no priority is derived from the label.

## Scope
`--force` in `options`. Also `create_args`: it looks for `--labels`, but Backlog.md's long option is `--label`, so `create ... --label P0` derives no priority either. Compare the other options without a value in `task create --help` and `task edit --help` of the pinned version.

## Out of scope
Other backlog commands, and what Backlog.md saves.

## Verification
Failing tests first, in `tests/test_task_fields.py`.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 task edit with --force directly before -s Done prints the same reminders as without --force
- [x] #2 task edit -s Done --force -l P3,x prints no message about a task named after the labels
- [x] #3 task create derives the priority from the label after --force, and from --label as from -l
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
options() in task_fields.py now knows that --force takes no value, and create_args reads --label beside -l and --labels. --force was the only valueless option of task edit and task create in Backlog.md 2.1.0 that was missing. Tests failed first for all three criteria. check --full green (312 s). Done by the coordinator, so there was no handoff to read. Users get it with the next release. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
