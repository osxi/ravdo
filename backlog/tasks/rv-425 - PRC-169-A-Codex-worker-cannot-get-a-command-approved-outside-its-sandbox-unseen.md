---
id: RV-425
title: >-
  [PRC-169] A Codex worker cannot get a command approved outside its sandbox
  unseen
status: To Do
assignee: []
created_date: '2026-12-28T16:15:59Z'
labels:
  - P1
  - size-S
  - lane-process
  - needs-decision
milestone: m-11
dependencies: []
priority: high
type: bug
ordinal: 422000
workflow_history:
  - at: '2026-12-28T16:15:59Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
What ravdo says about the Codex sandbox is true.

## Why (user value)
Why: security. SECURITY.md says a Codex worker's commands run inside its workspace-write sandbox. Launch passes `-a on-request`, and on 2026-12-28 (RV-420, codex-cli 0.180.0) the session recorded `approvals_reviewer: auto_review`: Codex's own reviewer approved 8 commands outside the sandbox, among them `.ravdo/ravdo check`, which runs the worktree's code with the user's permissions. The watcher never said BLOCKED. The commands were harmless and no approval was saved in the user's Codex rules.

## Scope
Find where auto_review comes from (it is not in the user's config.toml; perhaps a Codex default). Then choose in `worker_launch.py`: never ask (refused commands fail, as for Claude workers), or send approvals to a person. Tests first, then a live launch.

## Out of scope
The Claude sandbox. Making ravdo's own suites pass inside the Codex sandbox.

## Open questions
- [ ] Should a Codex worker be refused outright (its check then fails on `ps` and localhost, and the coordinator runs it), or should each request wait for a person?
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A Codex worker launched by ravdo cannot run a command outside its sandbox without the human or the coordinator approving it, or SECURITY.md states plainly that it can
- [ ] #2 A live Codex launch shows it: a command that needs localhost or ps is refused or reported as BLOCKED
- [ ] #3 SECURITY.md, delegation.md and worker-sandbox.md say what holds for Codex
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
