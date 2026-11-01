---
id: doc-cir-21
title: 'CIR-0021: RV-94: worker launch targets the project it runs in'
type: other
created_date: '2026-11-01'
---

# CIR-0021: RV-94: worker launch targets the project it runs in

Status: done 2026-11-01 · Tasks: RV-94 · Decisions: none · Commits: see the Merge RV-94 commit

Provider and model: codex gpt-6.1-sol medium.

**Scope / outcome.** `worker launch` resolves the focused (or `HERDR_WS`) workspace from Herdr's list and compares its repository with the current project before creating anything. A mismatch is refused with both paths and a remedy; unknown workspace ids fail before creation. `--allow-repo-mismatch` is an explicit leading override.

**Changes.** framework/lib/ravdo/worker.py, tests/test_worker.py (fake-Herdr tests pin the nested worktree.repo_root field and cover matching, mismatch, override, linked worktrees and unknown ids).

**Verification.** `check --full` green after the merge (115s). Not verified: a live launch (covered by the fake-Herdr suite).

**Deviations.** An explicit flag rather than treating `HERDR_WS` as permission to bypass the guard. Repositories compare by resolved git common directory so linked worktrees and path aliases match. Workspaces are always listed, even with `HERDR_WS` set.

**Discoveries and limits.** The worker parked on an approval prompt for an env-prefixed local probe command; the coordinator answered it once. That gap is RV-104.

**Follow-ups.** RV-95 (trust prompt), RV-96 (default branch), RV-104 (approval prompts).

## Integration notes (coordinator)

Merge conflicted only on the task file (assignee, date, notes); kept the worker's date and both notes.
