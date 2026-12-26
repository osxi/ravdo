---
id: RV-407
title: '[CORE-113] Marking a task Done by its number alone does not end in a traceback'
status: To Do
assignee: []
created_date: '2026-12-26T01:58:07Z'
updated_date: '2026-12-26T14:43:00Z'
field_updated_at:
  content: '2026-12-26T14:43:00.346Z'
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
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. Found on 2026-12-25. `.ravdo/ravdo backlog task edit 301 -s Done` saves the edit, because Backlog.md takes a bare number, and then ends with a Python traceback (`no task 301`): the reminder step after a Done edit, `passthrough` in `backlog_md.py`, looks the task up by its full id only. The person cannot tell that the edit was saved, and the telemetry reminder is lost.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `backlog task edit 301 -s Done` prints the same reminders as with `RV-301`, and no traceback
- [ ] #2 An id that the reminder step cannot find never turns a saved edit into an error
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
Approved by the human on 2026-12-26 for the next session, done by the coordinator, so it can be in v0.7.0.
<!-- SECTION:NOTES:END -->
