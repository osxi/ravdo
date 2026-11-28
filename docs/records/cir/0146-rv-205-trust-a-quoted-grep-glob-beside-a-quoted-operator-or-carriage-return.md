---
id: doc-cir-146
title: 'CIR-0146: RV-205: trust a quoted grep glob beside a quoted operator or carriage return'
type: other
created_date: '2026-11-27'
---

# CIR-0146: RV-205: trust a quoted grep glob beside a quoted operator or carriage return

Worker: claude sonnet high (provider, model, effort).

Status: done <date> · Tasks: RV-205 · Decisions: None · Commits: f0c0470, 808da43

**Scope / outcome.** `worker approve` allows `grep -e ";" -e "/home/[x]" notes.txt`: a quoted
operator or carriage return alone no longer has a quoted pattern checked as a path.

**Changes** (significant only). approvals.py `live_globs()`; tests; worker-approvals.md;
CHANGELOG.

**Verification** RED then GREEN; approvals, worker and related suites full OK; fast check
`All checks passed. (126s)`. Differential in bash 5.2, dash and busybox sh: no outside read on
newly allowed lines. Not verified: a live prompt, zsh, older bash, macOS.

**Deviations.** Guard kept beside unquoted globs, and for redirects and expansions.

**Discoveries and limits.** `{v}>file` hides a `grep` file from the policy, and a glob can expand
into a `grep` option; both predate this slice. The Bash tool's `grep` may be ugrep.

**Follow-ups** (task ids). PRC-085 (RV-230), PRC-086 (RV-231), PRC-087 (RV-232), ids assigned when filed.

## Implementation notes (worker)
Reachable from a fresh start: `worker approve` judges every prompt with the new rule.

## Integration notes (coordinator)

## Implementation notes (worker)

## Integration notes (coordinator)
Merged with worker finish; check --full green, first pass. CDR candidate (narrow the guard, not retire it, beside an unquoted glob) accepted: the task's keep-the-guard-if-unclear rule. Follow-up ids renumbered PRC-085..087 (PRC-085 (RV-230)..082 taken by RV-211's). The P1 follow-up is a pre-existing gap: grep -e {v}>o -e /etc/passwd is allowed and bash reads the file. Not verified: a live approval prompt, zsh, macOS shells. Reachable: worker approve on a worker's grep prompt. Follow-ups: RV-230 RV-231 RV-232 .
