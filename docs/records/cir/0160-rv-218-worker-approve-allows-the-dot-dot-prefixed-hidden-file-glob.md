---
id: doc-cir-160
title: 'CIR-0160: RV-218: worker approve allows the dot-dot-prefixed hidden-file glob'
type: other
created_date: '2026-11-28'
---

# CIR-0160: RV-218: worker approve allows the dot-dot-prefixed hidden-file glob

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-218 · Decisions: None · Commits: see branch feat/rv-218-dotdot-hidden-glob

**Scope / outcome.** `worker approve` allows `ls ..?*`; `cat ..*/x` still escalates.

**Changes** (significant only). `approvals.py`: `NOT_DOTDOT` accepts `..?` as a safe component
start; tests; `worker-approvals.md`; CHANGELOG.

**Verification** RED: `'escalate' != 'allow' : ls ..?*`. GREEN: 14 related modules under
`test --full`; worker `check --jobs 4`: `All checks passed. (348s)`; coordinator `check --full`
green. Differential: 6,019 newly allowed words expanded under dash, busybox sh, bash 5.2.37
(posix, and `globskipdots` off with `dotglob`/`extglob`): none yielded `..`; control `..*` did.
Not verified: a live prompt, zsh, older bash, macOS.

**Deviations.** Prefix rule as in RV-210: any unquoted component starting `..?` is exempt, so
`ls ..??` and `cat ..?/x` are allowed too; CIR-0140's `..??` escalation was changed on purpose.

**Discoveries and limits.** Bracket forms such as `..[!.]` still escalate.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable through normal `worker approve`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed.
