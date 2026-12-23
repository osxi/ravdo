---
id: doc-cir-254
title: 'CIR-0254: RV-348: a finished, uncommitted Codex worktree is done, awaiting the coordinator''s commit'
type: other
created_date: '2026-12-23'
---

# CIR-0254: RV-348: a finished, uncommitted Codex worktree is done, awaiting the coordinator's commit

**RV-348: a finished, uncommitted Codex worktree is done, awaiting the coordinator's commit.**

Status: done · Tasks: RV-348 · Decisions: CIR-0237, CIR-0253 read; none new.

**Scope / outcome.** `worker watch` reports a finished Codex worktree with uncommitted changes as
`DONE, awaiting your commit` and returns 0. `worker finish` refuses it before merging and names the
diff to read and the commit step. Claude workers behave as before.

**Verification.** RED then GREEN in `test_worker` and `test_worker_finish`; `check --jobs 4`: All
checks passed. No live Codex worker.

**Discoveries and limits.** The old dirty line needed more commits than the minimum, so a Codex
worker never reached it. A Codex worker that changes no file still gets no done signal
(`worker-monitors.md`, Known limitations).

## Implementation notes (worker)

## Integration notes (coordinator)

**Integration.** Merged as 08d744a (claude sonnet medium, no corrections). `check --full`: All checks passed (829s, three workers sharing the machine); hosted CI passed. Not verified: a live Codex worker.
