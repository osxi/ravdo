---
id: RV-373
title: '[CORE-098] Move a project''s workflow out and back with one command each way'
status: In Progress
assignee:
  - '@rv373'
created_date: '2026-12-23T23:55:35Z'
updated_date: '2026-12-24T01:07:59Z'
field_updated_at:
  status: '2026-12-24T01:07:59.115Z'
  assignee: '2026-12-24T01:07:59.115Z'
  content: '2026-12-24T01:07:59.115Z'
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
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Third slice of RV-368; design in ADR-0009 (points 1, 2, 7 and 9).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 ravdo workflow external <path> and ravdo workflow internal move the files ADR-0009 lists and commit in both repositories, and a round trip restores the same files
- [ ] #2 Both refuse a dirty checkout or a live worker, change nothing when they refuse, and warn that Git history keeps the old copies
- [ ] #3 AGENTS.md and CLAUDE.md become fixed stubs, and ravdo instructions prints the full instructions
- [ ] #4 check fails with a clear message on a workflow file that is tracked, staged or not ignored in the code repository, on a changed stub, and on a task id in an unpushed commit
- [ ] #5 init offers the option with off as the default, and the guide says when to use it and how to switch an existing project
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
Launched rv373: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
