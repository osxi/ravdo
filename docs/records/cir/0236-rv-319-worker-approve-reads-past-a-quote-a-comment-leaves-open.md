---
id: doc-cir-236
title: 'CIR-0236: RV-319: worker approve reads past a quote a comment leaves open'
type: other
created_date: '2026-12-21'
---

# CIR-0236: RV-319: worker approve reads past a quote a comment leaves open

**Scope / outcome.** With default rules `git status # don't` is allowed; `git push # don't` is now
denied instead of escalated.

**Changes** (significant only). `approvals.py`: `close_comment()`, used by `classify()` when a
line cannot be split. Tests, `worker-approvals.md`, CHANGELOG.

**Verification.** RED then GREEN; approvals and worker suites under `test --full`; worker
`check --jobs 4`: `All checks passed. (247s)`. Differential: 4000 lines, 0 differences.

**Deviations.** Newly denied lines; `!`, a final backslash and substitutions still escalate.

**Discoveries and limits.** Interactive zsh drops `!"` as history expansion, which moves quote
boundaries. A differential that runs only `-c` shells does not see it. The older balanced-quote
path still allows two such lines that run `rm` in interactive zsh (unchanged from `97c611b`).

**Follow-ups** (task ids). PRC-154 (RV-334) (id to be confirmed).

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (4614c52): `check --full` `All checks passed. (251s)`, hosted CI passed. Worker claude sonnet high, first pass. The loosening is the task's criterion (a comment's open quote is closed before judging); lines with `!`, a final backslash, `$(`, `${`, `<<` or a backtick still escalate, and some lines move from escalate to deny (`git push # don't`). Recorded here, not as a CDR. Discovery: an older allow hole with `!` history expansion and balanced quotes in interactive zsh (not `bash -c`/`zsh -c`); follow-up RV-334 (PRC-154, P2). Not verified: a live prompt, older bash, macOS.
