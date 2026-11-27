---
id: doc-cir-133
title: 'CIR-0133: RV-189: a glob that can match dot-dot escalates'
type: other
created_date: '2026-11-26'
---

# CIR-0133: RV-189: a glob that can match dot-dot escalates

Worker: claude sonnet medium (provider, model, effort).

Status: done · Tasks: RV-189 · Decisions: None · Commits: 846a8ff

**Scope / outcome.** `worker approve` escalates a command with an unquoted glob that can match
`..`, such as `cat .?/x` or `cat .[.]/x`; deny rules still deny.

**Changes** (significant only). approvals.py `DOTDOT`, `Word.dotdot`, `mask_globs()`,
`classify()`; tests; worker-approvals.md; CHANGELOG.

**Verification** RED then GREEN; approvals, worker and doctor-checks full suites OK; fast check
`All checks passed. (264s)`. Differential of 93,487 lines in dash, busybox and bash 5.2: base
allowed words that expand outside, the branch none. Not verified: a live prompt, zsh, older bash.

**Deviations.** Escalates wherever the glob sits; over-escalates `.??*` and `.[!.]*`.

**Discoveries and limits.** In the tested shells only a literal leading dot, quoted or not, let a
pattern match `..`. bash 5.2 defaults (`globskipdots`) never match it.

**Follow-ups.** RV-210 (PRC-076: hidden-file globs that cannot match `..`).

## Implementation notes (worker)
Reachable from a fresh start: `worker approve` judges every prompt with the new rule.

## Integration notes (coordinator)
CDR candidate (escalate, not deny) dismissed: it applies the human's 2026-11-26 RV-174 choice that a path hidden by an expansion escalates. Merged by hand (the human's uncommitted Groma edits); check --full green (398s).
