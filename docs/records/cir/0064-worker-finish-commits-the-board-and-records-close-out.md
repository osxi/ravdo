---
id: doc-cir-64
title: 'CIR-0064: worker finish commits the board and records close-out'
type: other
created_date: '2026-11-12'
---

# CIR-0064: worker finish commits the board and records close-out

Status: done 2026-11-12 · Tasks: RV-141 · Decisions: none · Commits: 52330fa, merge ab619a4

**Scope / outcome.** `worker finish` and `worker close` commit the board and records changes at the end of close-out, limited to `backlog/` and `docs/records/`, before any opt-in push. Dirt left elsewhere is named, never committed. The automation-audit close-out row is now automated.

**Changes** (significant only). `worker_finish.commit_board`: `git add -A` and `git commit --only` on the existing `BOARD_PATHS`, message "Close out RV-N: board and records", then prints anything still dirty outside them. Called from `finish` (before the push) and `close`. integration.md step 12 and Scripted steps.

**Verification** Worker: RED captured (4 failures in test_worker_finish), `test --full` OK (52 modules), `check --jobs 4` green. Coordinator: `worker finish RV-141` ran `check --full`: All checks passed (47s). Not verified: a real Herdr wave with the new code (this finish ran the pre-merge module).

**Deviations.** The coordinator's CIR, criteria and Done edits happen after finish, so they still need a commit (RV-147). Paths are a constant, not read from the adapters (RV-148). Provider/model/effort: claude/sonnet/high.

**Discoveries and limits.** None beyond the follow-ups.

**Follow-ups** (task ids). RV-147, RV-148.
