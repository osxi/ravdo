---
id: RV-372
title: '[CORE-097] A full wave works across a code and a workflow repository'
status: Done
assignee:
  - '@rv372'
created_date: '2026-12-23T23:55:32Z'
updated_date: '2026-12-24T01:44:59Z'
field_updated_at:
  status: '2026-12-24T01:44:59.019Z'
  assignee: '2026-12-24T01:07:47.165Z'
  content: '2026-12-24T01:44:59.019Z'
labels:
  - P2
  - size-L
  - lane-process
milestone: m-11
dependencies:
  - RV-371
priority: medium
type: feature
ordinal: 369000
workflow_history:
  - at: '2026-12-23T23:55:33Z'
    status: To Do
  - at: '2026-12-24T01:07:47Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T01:44:59Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Second slice of RV-368; design in ADR-0009 (points 5 to 7).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 With the option on, launch, watch, finish and close work in a scratch project: the code repository gets the merge, the workflow repository gets the claim, board and record commits
- [x] #2 A sandboxed worker reads the board and records and is refused when it writes to the workflow repository
- [x] #3 Finish pushes the code before the workflow, and a rerun after a stop at any step completes it without repeating a merge or commit
- [x] #4 Merge and claim commits in the code repository name no task id or task branch; agent attribution lines stay
- [x] #5 With the option off, commits, messages and pushes are unchanged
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
Launched rv372: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: worker launch, watch, finish, close and commit work with the workflow in a second repository. The code gets one merge, 'Merge finished work', and is pushed first; the claim, close-out and records are commits in the workflow repository; a stopped finish can be run again. Merge eb2fa0a. Checked: check --full green; by the coordinator, a live sandboxed worker read the board and was refused all six writes to the workflow folder, and a finish on two scratch repositories with the real Backlog.md CLI left no task id, title or branch in the code history. Hosted CI: both Linux jobs passed, macOS not waited for. Not verified: a linked launch under Herdr with a live agent. CDR candidates dismissed: ADR-0009 points 6 and 7 cover the message, the push order and the rerun. No CIR needed. Reachable: the usual ravdo worker commands once ravdo.workflow is set.
<!-- SECTION:FINAL_SUMMARY:END -->
