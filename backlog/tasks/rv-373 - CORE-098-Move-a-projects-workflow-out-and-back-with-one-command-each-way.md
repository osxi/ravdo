---
id: RV-373
title: '[CORE-098] Move a project''s workflow out and back with one command each way'
status: Done
assignee:
  - '@rv373'
created_date: '2026-12-23T23:55:35Z'
updated_date: '2026-12-24T02:32:32Z'
field_updated_at:
  status: '2026-12-24T02:32:32.516Z'
  assignee: '2026-12-24T01:07:59.115Z'
  content: '2026-12-24T02:32:32.516Z'
labels:
  - P2
  - size-L
  - lane-install
milestone: m-11
dependencies:
  - RV-371
priority: medium
type: feature
ordinal: 370000
workflow_history:
  - at: '2026-12-23T23:55:36Z'
    status: To Do
  - at: '2026-12-24T01:07:59Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T02:32:32Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4, 5], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Third slice of RV-368; design in ADR-0009 (points 1, 2, 7 and 9).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 ravdo workflow external <path> and ravdo workflow internal move the files ADR-0009 lists and commit in both repositories, and a round trip restores the same files
- [x] #2 Both refuse a dirty checkout or a live worker, change nothing when they refuse, and warn that Git history keeps the old copies
- [x] #3 AGENTS.md and CLAUDE.md become fixed stubs, and ravdo instructions prints the full instructions
- [x] #4 check fails with a clear message on a workflow file that is tracked, staged or not ignored in the code repository, on a changed stub, and on a task id in an unpushed commit
- [x] #5 init offers the option with off as the default, and the guide says when to use it and how to switch an existing project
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
Launched rv373: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: ravdo workflow external and internal move a project's workflow to a second repository and back, with a commit in each; ravdo instructions prints the full instructions behind the stubs; check guards the code repository; init --workflow starts a project that way (off by default). Merge 5e419a7. Checked: check --full green; by the coordinator with the real Backlog.md CLI on the code merged with RV-372: a round trip restored every file, a dirty checkout was refused, and check caught a task id and a staged ravdo.toml. One correction round: both switches now refuse while a finish or close is half done. Hosted CI: both Linux jobs passed, macOS not waited for. Not verified: a hosted remote, CI with RAVDO_WORKFLOW, a live agent following the stubs. CDR candidates: the trimmed .gitignore block was accepted by the human (ADR-0009 update); the other two are details of ADR-0009 points 7 and 9, in plugins.md. Follow-up: CORE-100 (privacy scan of the workflow repository). No CIR needed. Reachable: the guide, 'A private workflow repository'.
<!-- SECTION:FINAL_SUMMARY:END -->
