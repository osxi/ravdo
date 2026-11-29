---
id: doc-cir-151
title: 'CIR-0151: RV-223: a project can turn off the changelog guard and keep the union rule'
type: other
created_date: '2026-11-28'
---

# CIR-0151: RV-223: a project can turn off the changelog guard and keep the union rule

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-223 · Decisions: None (human answer in the task) · Commits: 1e1ca7a

**Scope / outcome.** `[check] changelog_guard = false` removes the built-in `changelog` step of
`check`; `.gitattributes` keeps `merge=union` on `[project] changelog`.

**Changes** (significant only). `check.py` step condition; `changelog_check.guard` warns on a
non-boolean value; doctor optional key; README, `checks.md`, CHANGELOG; tests in
`test_changelog_check`, `test_gitattributes`, `test_doctor_checks`.

**Verification** RED: 6 failures. GREEN: 15 related modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (272s)`; coordinator `check --full` green. Not verified: a
release upgrade with the key set, non-Linux.

**Deviations.** The key is optional and outside `config.DEFAULTS` (no shape change, no migration,
as for `project.changelog` in CIR-0128). Only boolean `false` turns the guard off; any other
non-boolean keeps it on with a warning, so a typo cannot silently drop the guard.

**Discoveries and limits.** With the key off, no built-in step catches a bad union merge of the
changelog. `[check.extra]` jobs are unaffected, which matters for RV-222.

**Follow-ups** (task ids). None; RV-133 should also cover `check.changelog_guard`.

## Implementation notes (worker)

Reachable after `ravdo init` by adding `[check] changelog_guard = false` (the README shows it).

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed.
