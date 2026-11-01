---
id: RV-95
title: '[CORE-059] Worker launch handles the agent trust prompt in a new project'
status: In Progress
assignee:
  - '@rv95'
created_date: '2026-11-01 15:56'
updated_date: '2026-11-01 18:52'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-9
dependencies: []
priority: medium
type: bug
ordinal: 93000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found in the RV-25 scratch run (2026-10-31).

The first launch in a fresh project parks the worker on Claude's folder-trust prompt, whose default is 'No, exit'. The launcher prints 'not ready (trust prompt?); confirming', presses Enter, and the worker exits, then the contract send fails with 'not an active named agent'. Decide and implement: select 'Yes' only when the worktree is under a project the human has trusted at install, otherwise stop with a clear message telling the human what to do.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A fresh worktree never has its trust prompt answered 'No' by the launcher
- [ ] #2 When trust is missing the launch stops with an actionable message and leaves no half-started worker
- [ ] #3 init or the worker docs say how trust is granted for worker worktrees
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed 2026-11-01 by coordinator. Provider/model/effort: codex/gpt-6.1-sol/medium.
<!-- SECTION:NOTES:END -->
