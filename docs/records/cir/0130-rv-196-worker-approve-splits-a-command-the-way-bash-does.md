---
id: doc-cir-130
title: 'CIR-0130: RV-196: worker approve splits a command the way bash does'
type: other
created_date: '2026-11-26'
---

# CIR-0130: RV-196: worker approve splits a command the way bash does

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-26 · Tasks: RV-196 · Decisions: None · Commits: 4787f78

**Scope / outcome.** `worker approve` splits a command as bash does for quoted operators,
redirect descriptors, `>&-`/`<&-` and carriage returns, closing denied-file bypasses in `grep`.

**Changes** (significant only). approvals.py `tokenize()`, `Word.operator`/`descriptor`, `lex()`,
`split()`, `judge()`; tests; worker-approvals.md; CHANGELOG.

**Verification** RED then GREEN; nearby full suites OK; fast check `All checks passed. (259s)`.
Differential: 123,643 lines against base; 40,000 `grep` lines against bash, 0 mismatches. Not
verified: a live prompt, other shells, a populated directory.

**Deviations.** Also fixes `>&-x`, found by the bash differential. Some verdicts loosen where
base misread the line; `git push\r` now escalates instead of denying. RV-177 guards kept.

**Discoveries and limits.** The pane parser splits on carriage returns, so such a command
escalates before reaching these rules.

**Follow-ups** (task ids). PRC-074 task, id assigned when filed.

## Implementation notes (worker)
Reachable from a fresh start: `worker approve` uses the new splitter.

## Integration notes (coordinator)
Reviewed the loosened verdicts (quoted operators are words; `\r` is word text; a bash syntax error allows since nothing runs; `git push\r` escalates): each matches bash and none lets a command read outside the worktree. No review-debt. CDR candidates: none. Merged by hand (the main checkout had the human's uncommitted Groma edits, so `worker finish` refused); check --full green (338s).
