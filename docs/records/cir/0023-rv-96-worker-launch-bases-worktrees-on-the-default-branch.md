---
id: doc-cir-23
title: 'CIR-0023: RV-96: worker launch bases worktrees on the default branch'
type: other
created_date: '2026-11-01'
---

# CIR-0023: RV-96: worker launch bases worktrees on the default branch

Status: done 2026-11-01 · Tasks: RV-96 · Decisions: none · Commits: see the Merge RV-96 commit

Provider and model: codex gpt-6.1-sol medium.

**Scope / outcome.** `worker launch`, the claim reminder and `worker watch` base worktrees on the repository's default branch instead of assuming `main`. Detection is offline, in this order: `[policy].base_branch`, origin's locally recorded HEAD, local main or master, then the primary worktree's current branch. `init` records the detected branch in project policy.

**Changes.** config.py (shared resolver and the `[policy].base_branch` key), worker.py, install.py, framework/data/config_shape.json (new key), README.md (precedence and override), tests in test_worker.py and test_install.py using real git worktrees.

**Verification.** `check --full` result on the merge is in the task notes. Not verified: a live Herdr launch (fake Herdr and board, real git).

**Deviations.** `[policy].base_branch` instead of coupling to `telemetry.base_branch`. The primary git directory's HEAD is the fallback, so a linked worker worktree cannot pick its own feature branch.

**Discoveries and limits.** One integration test hung because its handoff directory was not git-ignored; the fixture was fixed and the fake agent states bounded. During the run /tmp ran out of inodes from leaked test directories (RV-105).

**Follow-ups.** RV-105.

## Integration notes (coordinator)

Conflict only in the task file; resolved as for RV-95. The new config key updated the shape snapshot, which RV-101's test requires.
