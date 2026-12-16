---
id: doc-cir-203
title: 'CIR-0203: RV-292: worker approve escalates a quoted `>&` target'
type: other
created_date: '2026-12-16'
---

# CIR-0203: RV-292: worker approve escalates a quoted `>&` target

Worker: claude sonnet high.

Status: done 2026-12-16 · Tasks: RV-292 · Decisions: CDR-0010, CDR-0012 (applied) · Commits: 44fdf10

**Scope / outcome.** bash reads `>&word` as `&>word` and expands the word a second time, so the allowed line `cat a >&\$\(git\ push\)` ran a denied command (found in RV-281). `worker approve` now escalates any `>&` target that has a quoted or escaped part.

**Changes** (significant only). `approvals.py`: `Word.quoted`, `reread_risk()`, reported last so no existing verdict changes. Four tests in `test_approvals.py`; `worker-approvals.md`; CHANGELOG.

**Verification** RED: 16 failing cases. bash 5.2.37 probe: only `>&` and `1>&` expand the target twice (`$(...)`, backticks, process substitution, `$HOME`, `~`, globs, braces); `2>&`, `<&`, `&>` and `>` expand once. Seeded 4000-line differential: 0 violations, 319 with the rule disabled. Worker `check --jobs 4`: `All checks passed.`; coordinator `check --full` green at merge. Not verified: macOS, other bash versions, zsh and dash, a live prompt.

**Deviations.** Any quoting escalates (`>&'out.txt'` needs `--once`); the descriptor is not judged. Escalate, not deny: deny rules do not read inside the target.

**Discoveries and limits.** The rule sees only lines a worker prompts for (RV-299). A hidden command substitution can still be answered with `--once` (RV-300).

**Follow-ups** (task ids). RV-299, RV-300.

## Implementation notes (worker)

Reachable: `worker approve` and `worker watch` use this policy by default; installed projects get it on `upgrade`.

## Integration notes (coordinator)

Added to batch 10 by the human (P0) before RV-284. Merged with `worker finish`; `check --full` green; pushed. Follow-up ids renumbered.
