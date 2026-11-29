---
id: doc-cir-152
title: 'CIR-0152: RV-222: this repo runs the changelog guard once'
type: other
created_date: '2026-11-28'
---

# CIR-0152: RV-222: this repo runs the changelog guard once

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-222 · Decisions: None · Commits: 6c9f1c1

**Scope / outcome.** This repository's `check` runs one changelog guard, the `[check.extra]
changelog` job; `ravdo.toml` sets `[check] changelog_guard = false` (RV-223).

**Changes** (significant only). `ravdo.toml`; `RepoCheckTest` in `tests/test_changelog_check.py`;
CONTRIBUTING; CHANGELOG.

**Verification** RED: `2 != 1`. GREEN: 11 related modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (295s)`; coordinator `check --full`: `All checks passed.
(425s)`. Not verified: `check` with the changelog removed (the job command is tested), non-Linux.

**Deviations.** The script job stays and the built-in step goes, because the built-in step passes
on a missing file.

**Discoveries and limits.** The guard now reports after the quick steps. Scratch and installed
project tests still cover the built-in step.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable in a fresh clone: `check` reads the committed `ravdo.toml`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed.
