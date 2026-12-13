---
id: doc-cir-200
title: 'CIR-0200: RV-281: worker approve escalates a glob redirect target'
type: other
created_date: '2026-12-13'
---

# CIR-0200: RV-281: worker approve escalates a glob redirect target

Worker: claude sonnet high.

Status: done 2026-12-13 · Tasks: RV-281 · Decisions: CDR-0010, CDR-0012 (applied) · Commits: e0d3710

**Scope / outcome.** `worker approve` escalates an output redirect whose target is a glob. Before, `cat notes.txt >*` and `cat notes.txt >^x` were allowed, and zsh writes to every match.

**Changes** (significant only). `approvals.py`: `redirect_risk()`, reported after every other reason so no existing verdict changes. Four tests in `test_approvals.py`; `worker-approvals.md`; CHANGELOG.

**Verification** RED: 13 failing cases. zsh 5.9 probe: `>*` wrote all nine seeded files. Seeded 4000-line differential: 213 violations without the check; with it, 3 allowed lines remain, all literal `>&word` names. Worker `check --jobs 4`: `All checks passed.`; coordinator `check --full` green at merge. Not verified: macOS, other zsh versions and options, a live prompt.

**Deviations.** Output redirects only (input globs only read). Any glob target escalates, even one with a single match, which is looser than zsh.

**Discoveries and limits.** bash expands a `>&word` target a second time, so an allowed line such as `cat a >&\$\(git\ push\)` can run a command (P0, RV-292).

**Follow-ups** (task ids). RV-292.

## Implementation notes (worker)

Reachable: `worker approve` and `worker watch` use this policy by default; installed projects get it on `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. CDR candidates: none.
