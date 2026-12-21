---
id: RV-340
title: >-
  [PRC-157] Honest security boundary before the flip: SECURITY.md, no Codex
  allow rule that runs worktree code, a gate on outside diffs
status: In Progress
assignee:
  - '@rv340'
created_date: '2026-12-21 19:23'
updated_date: '2026-12-21 19:51'
labels:
  - P0
  - size-M
  - lane-process
milestone: m-10
dependencies: []
priority: high
type: feature
ordinal: 337000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Codex is not inside the boundary today: a Codex allow rule runs the command outside the sandbox, and because `.ravdo/ravdo` and `git commit` are allowed, a Codex worker's tests and hooks run unsandboxed. The OS sandbox (S1) lands after the flip, so SECURITY.md must say what is and is not a boundary until then. Covers RV-330 (a redirect bypasses the Codex changelog review).
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 SECURITY.md: threat model, what is and is not a boundary (the OS sandbox is not enforced until S1), private vulnerability reporting
- [ ] #2 Shipped Codex rules allow nothing that runs worktree code (`.ravdo/ravdo`, `git commit` with hooks); commits go through a hook-free path or the coordinator; RV-330's `git push 2>&1` case is answered and recorded
- [ ] #3 Coordinator docs: read an outside diff before `worker finish` runs its code, and a human gate before pushing contributed work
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
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W1, sonnet high, P0. Codex commits go through the coordinator: a Codex worker leaves changes uncommitted with a handoff; the coordinator reads the diff, commits and runs check outside the worker. Answer and record RV-330's `git push 2>&1` case. Commit as a separate command; write test files and handoffs with Edit/Write (no heredocs carrying command strings).

Launched rv340: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->
