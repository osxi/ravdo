---
id: RV-407
title: '[CORE-113] Marking a task Done by its number alone does not end in a traceback'
status: Done
assignee:
  - '@coordinator'
created_date: '2026-12-26T01:58:07Z'
updated_date: '2026-12-26T15:09:55Z'
field_updated_at:
  status: '2026-12-26T15:09:55.378Z'
  assignee: '2026-12-26T15:09:52.729Z'
  content: '2026-12-26T15:09:54.067Z'
labels:
  - P3
  - size-S
  - lane-core
milestone: m-11
dependencies: []
priority: low
type: bug
ordinal: 404000
workflow_history:
  - at: '2026-12-26T01:58:07Z'
    status: To Do
  - at: '2026-12-26T15:09:52Z'
    from: To Do
    status: In Progress
  - at: '2026-12-26T15:09:54Z'
    checked: {ac: [1, 2], dod: [1, 2, 3, 4, 5]}
  - at: '2026-12-26T15:09:55Z'
    from: In Progress
    status: Done
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. Found on 2026-12-25. `.ravdo/ravdo backlog task edit 301 -s Done` saves the edit, because Backlog.md takes a bare number, and then ends with a Python traceback (`no task 301`): the reminder step after a Done edit, `passthrough` in `backlog_md.py`, looks the task up by its full id only. The person cannot tell that the edit was saved, and the telemetry reminder is lost.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 `backlog task edit 301 -s Done` prints the same reminders as with `RV-301`, and no traceback
- [x] #2 An id that the reminder step cannot find never turns a saved edit into an error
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
Approved by the human on 2026-12-26 for the next session, done by the coordinator, so it can be in v0.7.0.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A Done edit by number alone (301, 0301, rv-0301) prints the same reminders as RV-301. When the reminder step cannot find the task it says the edit was saved, and the exit code stays 0. Done by the coordinator, commit 0cdb02f. Tests failed first, then passed; check --full green (408 s of tests beside a running worker). A user reaches it with any backlog task edit. No CIR, no follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
