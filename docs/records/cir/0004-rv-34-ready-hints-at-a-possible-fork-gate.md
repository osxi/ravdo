---
id: doc-cir-4
title: 'CIR-0004: RV-34: ready hints at a possible fork gate'
type: other
created_date: '2026-10-30'
---

# CIR-0004: RV-34: ready hints at a possible fork gate

Status: done 2026-10-31 · Tasks: RV-34 (also RV-8, RV-35, see integration notes) · Decisions: none · Commits: cdde31a

**Scope / outcome.** Provider codex, model gpt-6.1-sol (standard tier), effort medium. `ready` prints one line, `possible fork gate (needs-decision): RV-2, RV-12`, naming every open, non-archived needs-decision task. It is informational: eligibility, exit status and debt thresholds are unchanged, and the lane filter does not hide it.

**Changes** (significant only). board.py reuses the existing decisions list; two board tests.

**Verification** Worker: RED captured (hint absent), 17 board tests green, `check --jobs 4` All checks passed. Coordinator: `check --full --jobs 4` after the merge, All checks passed. Not verified: output when a decision task is also in the ready list.

**Deviations.** None in scope. The worker ran the whole suite without `--jobs 4` after an inherited RAVDO_JOBS broke an existing test.

**Discoveries and limits.** First real Codex run through `ravdo worker launch`. Two integration gaps surfaced: the trust prompt blocks `agent start`, not only `prompt` (fixed in RV-8 with a test), and an invalid model id is reported only in the pane. Valid ids come from `~/.codex/models_cache.json`.

**Follow-ups** (task ids). RV-52 (test isolation), RV-53 (launch detects a rejected model).

## Implementation notes (worker)

Hint reuses `decisions(tasks)`; numeric id order; see the handoff summary above.

## Integration notes (coordinator)

Merged with --no-ff, `check --full` green, telemetry harvested before the worktree was removed (2 sessions: one rejected-model attempt, one real). Same session also closed RV-8 (`ravdo worker launch|watch`, permission files, delegation.md section) and RV-35 (`policy.codex_retry_cap`, default 6) with no separate CIR.
