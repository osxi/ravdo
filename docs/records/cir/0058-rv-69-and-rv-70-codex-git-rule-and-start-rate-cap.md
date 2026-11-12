---
id: doc-cir-58
title: 'CIR-0058: RV-69 and RV-70 Codex git rule and start-rate cap'
type: other
created_date: '2026-11-11'
---

# CIR-0058: RV-69 and RV-70 Codex git rule and start-rate cap

Status: done 2026-11-11 · Tasks: RV-69, RV-70 · Decisions: none · Commits: e180ad2, 6aa9f54, merge a877189

**Scope / outcome.** Codex workers never rebase, merge or amend, because the git directory is read-only in their sandbox. The coordinator refreshes a stale Codex branch. `worker launch` refuses a Codex start over `policy.codex_starts_per_hour` (default 2) and says when the next slot opens.

**Changes** (significant only). `codex-worker.rules` forbids `git rebase|merge` and `git commit --amend`. The Codex contract gets a CODEX_GIT line. New key `policy.codex_starts_per_hour` in config defaults and the shape snapshot (0 disables the cap); successful Codex launches are recorded in the gitignored `reports/codex-starts.json`. delegation.md (Codex workers) and the worker contract state both rules.

**Verification** Worker: `test --full` 51 modules OK; `check --jobs 4` green. RED was not captured separately. Coordinator: `worker finish RV-69` ran `check --full`: All checks passed. RV-69 AC3 (watch reports a worker on an approval prompt) was already delivered by RV-104 (`BLOCKED: needs approval`). Not verified: the forbidden rules firing in a real Codex sandbox, or the cap in a live launch.

**Deviations.** Chose "coordinator rebases" over making the git dir writable. The cap counts launches from the checkout launch runs in. Provider/model/effort: claude/sonnet/medium (claim commit f20bfe5).

**Discoveries and limits.** The new config key must be named in the next release's CHANGELOG (RV-129).

**Follow-ups** (task ids). RV-135 (live Codex trial), RV-136 (cap shared across worktrees).
