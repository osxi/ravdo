---
id: RV-425
title: >-
  [PRC-169] A Codex worker cannot get a command approved outside its sandbox
  unseen
status: Done
assignee:
  - '@claude'
created_date: '2026-12-28T16:15:59Z'
updated_date: '2026-12-28T16:58:27Z'
field_updated_at:
  status: '2026-12-28T16:58:27.249Z'
  assignee: '2026-12-28T16:49:40.864Z'
  labels: '2026-12-28T16:49:40.864Z'
  content: '2026-12-28T16:58:27.249Z'
labels:
  - P1
  - size-S
  - lane-process
milestone: m-11
dependencies: []
priority: high
type: bug
ordinal: 422000
workflow_history:
  - at: '2026-12-28T16:15:59Z'
    status: To Do
  - at: '2026-12-28T16:49:40Z'
    from: To Do
    status: In Progress
  - at: '2026-12-28T16:58:27Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
What ravdo says about the Codex sandbox is true.

## Why (user value)
Why: security. SECURITY.md says a Codex worker's commands run inside its workspace-write sandbox. Launch passes `-a on-request`, and on 2026-12-28 (RV-420, codex-cli 0.180.0) the session recorded `approvals_reviewer: auto_review`: Codex's own reviewer approved 8 commands outside the sandbox, among them `.ravdo/ravdo check`, which runs the worktree's code with the user's permissions. The watcher never said BLOCKED. The commands were harmless and no approval was saved in the user's Codex rules.

## Scope
auto_review is a Codex default (feature `guardian_approval`, on in 0.180.0). Launch Codex with `-a never` in `worker_launch.py`, so that a refused command fails, as for Claude workers. Tests first, then a live launch.

## Out of scope
The Claude sandbox. Making ravdo's own suites pass inside the Codex sandbox.

## Open questions
- [x] Should a Codex worker be refused outright (its check then fails on `ps` and localhost, and the coordinator runs it), or should each request wait for a person? **Human 2026-12-28: refuse outright, with `-a never`.** The coordinator runs what the sandbox blocks after it has read the diff.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 A Codex worker launched by ravdo cannot run a command outside its sandbox without the human or the coordinator approving it, or SECURITY.md states plainly that it can
- [x] #2 A live Codex launch shows it: a command that needs localhost or ps is refused or reported as BLOCKED
- [x] #3 SECURITY.md, delegation.md and worker-sandbox.md say what holds for Codex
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
RED: the launch flag test and a new setup test failed first. Direct codex exec with default approvals got ps and a localhost bind through (2 escalations, auto_review); with never both were refused. Live Herdr launch with the new code, codex-cli 0.180.0: ps and the bind refused, 0 escalations, format worked offline. The probe skipped the board claim and was removed.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
A Codex worker in Herdr starts with -a never, so what its sandbox refuses fails and nobody, Codex's own reviewer included, can let it out. Headless workers already ran so. As nothing can be downloaded later, launch now runs setup for a Codex worker and copies the task to reports/. A Codex worker may not pass check where suites need ps, a port or the network; its contract says to name them, and the coordinator runs the check. SECURITY.md, delegation.md, worker-approvals.md, worker-sandbox.md and the guide say so. Done by the coordinator, so there was no handoff to read. check --full passed on the merged result (145 s). Users get it with a plain worker launch from the next release. No CIR needed.
<!-- SECTION:FINAL_SUMMARY:END -->
