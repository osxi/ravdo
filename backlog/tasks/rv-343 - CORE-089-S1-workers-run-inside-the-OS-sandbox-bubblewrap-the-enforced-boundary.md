---
id: RV-343
title: >-
  [CORE-089] S1: workers run inside the OS sandbox (bubblewrap), the enforced
  boundary
status: To Do
assignee: []
created_date: '2026-12-21 19:23'
updated_date: '2026-12-23 15:56'
labels:
  - P1
  - size-L
  - lane-core
milestone: m-11
dependencies: []
priority: high
type: feature
ordinal: 340000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Lands shortly after the flip. Starts with a spike: bubblewrap and socat are not installed on this machine.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Spike result recorded: bubblewrap and socat install and run here
- [ ] #2 A --settings file outside the worktree sets enabled, failIfUnavailable and allowUnsandboxedCommands: false
- [ ] #3 Edit/Write deny on .claude/** and .git; read deny on credential folders
- [ ] #4 Writes allowed only to git objects, worktrees/<name> and the worker's own refs, never hooks/ or config
- [ ] #5 Workers are offline after setup warms caches
- [ ] #6 Tokens are scrubbed from the sandboxed shell only; the provider's own auth variable stays
- [ ] #7 Acceptance: in a linked worktree under dontAsk, a worker runs check (with uvx ruff) and commits, and the narrowed git writes hold
- [ ] #8 doctor runs a live bubblewrap probe on Linux
- [ ] #9 SECURITY.md says the sandbox is enforced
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

2026-12-23: the human moved this ahead of the public flip. bubblewrap 0.12.0 and socat 1.8.0.3 are installed here and a first bwrap probe ran.
<!-- SECTION:NOTES:END -->
