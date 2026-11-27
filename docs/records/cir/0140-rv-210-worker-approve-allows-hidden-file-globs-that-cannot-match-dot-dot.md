---
id: doc-cir-140
title: 'CIR-0140: RV-210: worker approve allows hidden-file globs that cannot match dot-dot'
type: other
created_date: '2026-11-27'
---

# CIR-0140: RV-210: worker approve allows hidden-file globs that cannot match dot-dot

---
id: doc-cir-<number>
title: 'CIR-<NNNN>: RV-210: hidden-file globs that cannot match dot-dot are allowed'
type: other
created_date: '2026-11-27'
---

# CIR-<NNNN>: RV-210: hidden-file globs that cannot match dot-dot are allowed

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-27 · Tasks: RV-210 · Decisions: None · Commits: 91d3ce7

**Scope / outcome.** `worker approve` allows `ls .??*` and `ls .[!.]*`; `cat .?/x` still escalates
and deny rules still deny.

**Changes** (significant only). approvals.py `NOT_DOTDOT`, `tokenize()`; tests;
worker-approvals.md; CHANGELOG.

**Verification** RED then GREEN; approvals, worker, doctor-checks, process-docs and docs-budget
full suites OK; fast check `All checks passed. (374s)`. Differential in dash, busybox sh and bash
5.2: none of 8,286 newly unflagged words expanded to `..`. Not verified: a live prompt, zsh, older
bash.

**Deviations.** Prefix rule only, and only for wholly unquoted words; `.[^.]*`, `..?*` and `..??`
still escalate.

**Discoveries and limits.** A quoted `!` in `.["!".]*` does not negate, so the quote-stripped word
alone cannot decide the exemption.

**Follow-ups.** PRC-079 (`..?*`).

## Implementation notes (worker)
Reachable from a fresh start: `worker approve` judges every prompt with the new rule.

## Integration notes (coordinator)

## Implementation notes (worker)

## Integration notes (coordinator)
Merged with worker finish; check --full green, first pass. Reviewed: the exemption applies only to wholly unquoted words; RV-205 must keep the text == mark gate. Not verified: a live approval prompt, zsh, macOS shells. Reachable: worker approve on a worker's ls .??* prompt. Follow-ups: RV-218 .
