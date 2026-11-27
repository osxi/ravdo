---
id: doc-cir-136
title: 'CIR-0136: RV-199: a live Codex prompt shows only its own Reason line'
type: other
created_date: '2026-11-26'
---

# CIR-0136: RV-199: a live Codex prompt shows only its own Reason line

**Title:** RV-199: a live Codex prompt shows only its own Reason line

Status: done 2026-11-26 · Tasks: RV-199 · Decisions: None · Commits: 664c546

**Scope / outcome.** An older Codex block above a live one no longer supplies the live prompt's
`Reason:` line, so it is neither shown nor able to deny the live command.

**Changes** (significant only). approvals.py `codex_reason()`; tests; worker-approvals.md;
CHANGELOG.

**Verification** RED (3 failures) then GREEN; ten related modules passed with `--full`; fast check
`All checks passed. (130s)`. Not verified: a live or captured Codex pane. Worker: claude sonnet medium.

**Deviations.** A wrapped reason still shows its first line only.

**Discoveries and limits.** Confirms the limit CIR-0126 read from code: a stale reason was shown,
and it was also judged by the deny rules, so it could deny an allowed command.

**Follow-ups** (task ids). None.

## Implementation notes (worker)
Reachable from a fresh start: `worker approve` and the BLOCKED line show the reason.

## Integration notes (coordinator)
Diff reviewed (`above` and the raw lines share indexes); CDR candidates: none. Synthetic panes only; RV-170 covers real Codex panes. Merged by hand (the human's uncommitted Groma edits); check --full green (149s).
