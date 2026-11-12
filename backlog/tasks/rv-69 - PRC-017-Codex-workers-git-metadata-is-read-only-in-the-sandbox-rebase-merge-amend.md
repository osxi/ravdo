---
id: RV-69
title: >-
  [PRC-017] Codex workers: git metadata is read-only in the sandbox (rebase,
  merge, amend)
status: Done
assignee:
  - '@rv69'
created_date: '2026-10-31 02:45'
updated_date: '2026-11-12 02:43'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: bug
ordinal: 59000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-23 (Codex) stalled on 'git rebase main': 'could not create temporary .git/worktrees/.../rebase-merge: Read-only file system', then waited on an approval prompt nobody was watching. Codex workers can commit but not rewrite history or merge, so any request to rebase blocks them. Decide and document one rule: the coordinator rebases or merges Codex branches itself, or the launcher's worker.local.rules grants the worktree git dir as writable. The monitor should also report a worker sitting on an approval prompt.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 worker-contract and delegation.md say who rebases a Codex branch and how a stale branch is refreshed
- [x] #2 worker launch for Codex either makes the worktree git dir writable or the docs route rebases through the coordinator, proven by a test or a launch trial
- [x] #3 worker watch reports a worker blocked on an approval prompt, not only BLOCKED or idle
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Coordinator rebases/merges Codex branches; rules forbid rebase, merge, amend; approval-prompt reporting from RV-104. CIR-0058. Follow-up RV-135.
<!-- SECTION:FINAL_SUMMARY:END -->
