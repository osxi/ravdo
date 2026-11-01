---
id: doc-cir-22
title: 'CIR-0022: RV-95: worker launch stops at the agent trust prompt'
type: other
created_date: '2026-11-01'
---

# CIR-0022: RV-95: worker launch stops at the agent trust prompt

Status: done 2026-11-01 · Tasks: RV-95 · Decisions: none · Commits: see the Merge RV-95 commit

Provider and model: codex gpt-6.1-sol medium.

**Scope / outcome.** When a new worker agent is not ready (a folder-trust prompt, or any unknown blocker), `worker launch` no longer presses Enter blindly, which chose "No, exit" in Claude's dialog. It stops at either startup or contract submission, closes only the pane it created, keeps the checkout and branch, and prints manual trust and recovery steps (and the exact scoped cleanup command if closing fails).

**Changes.** framework/lib/ravdo/worker.py; tests/test_worker.py (both providers, both not-ready points, no keys sent, no retry, cleanup failure); framework/worker/README.md, README.md and framework/docs/process/delegation.md explain granting trust and recovering without reusing a branch slug.

**Verification.** `check --full` result on the merge is in the task notes. Not verified: the real Claude and Codex trust dialogs (fake-Herdr tests only); RV-25's scratch run should exercise it.

**Deviations.** Chose stop-and-explain for every unready agent: ravdo has no install-time trust record, so consent cannot be inferred.

**Discoveries and limits.** The RV-104 approval policy will also cover the trust prompt once built.

**Follow-ups.** None required; RV-96 (default branch) and RV-104 follow.

## Integration notes (coordinator)

Conflict only in the task file; resolved by keeping the claim's assignee, the worker's date and both notes.
