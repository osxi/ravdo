---
id: RV-95
title: '[CORE-059] Worker launch handles the agent trust prompt in a new project'
status: Done
assignee:
  - '@rv95'
created_date: '2026-11-01 15:56'
updated_date: '2026-11-09 03:59'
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
- [x] #1 A fresh worktree never has its trust prompt answered 'No' by the launcher
- [x] #2 When trust is missing the launch stops with an actionable message and leaves no half-started worker
- [x] #3 init or the worker docs say how trust is granted for worker worktrees
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed 2026-11-01 by coordinator. Provider/model/effort: codex/gpt-6.1-sol/medium.

Captured RED before implementation; full worker suite GREEN (24 tests). Chose manual trust: no install-time trust record exists, so agent_not_ready sends no keys, closes only the new worker pane, and reports manual recovery in the retained checkout. Cleanup failures include the exact pane-close command. README and worker folder-trust docs updated. Full test and final check results in reports/rv-95-handoff.md; status remains In Progress for coordinator review.

RV-112 reconcile (2026-11-08): #1 merge-time full-check result was not recorded (CIR-0022 points at notes that lack it); the code has passed every later check --full on main, which is the evidence used. #3 CIR-0022 linked; #5 none required.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Merged. Launch stops at an unready agent instead of pressing Enter, closes its pane and prints recovery. See CIR-0022.
<!-- SECTION:FINAL_SUMMARY:END -->
