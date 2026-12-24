---
id: RV-372
title: '[CORE-097] A full wave works across a code and a workflow repository'
status: In Progress
assignee:
  - '@rv372'
created_date: '2026-12-23T23:55:32Z'
updated_date: '2026-12-24T01:07:47Z'
field_updated_at:
  status: '2026-12-24T01:07:47.165Z'
  assignee: '2026-12-24T01:07:47.165Z'
  content: '2026-12-24T01:07:47.165Z'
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
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Second slice of RV-368; design in ADR-0009 (points 5 to 7).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 With the option on, launch, watch, finish and close work in a scratch project: the code repository gets the merge, the workflow repository gets the claim, board and record commits
- [ ] #2 A sandboxed worker reads the board and records and is refused when it writes to the workflow repository
- [ ] #3 Finish pushes the code before the workflow, and a rerun after a stop at any step completes it without repeating a merge or commit
- [ ] #4 Merge and claim commits in the code repository name no task id or task branch; agent attribution lines stay
- [ ] #5 With the option off, commits, messages and pushes are unchanged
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
Launched rv372: provider claude, model opus, effort high.
<!-- SECTION:NOTES:END -->
