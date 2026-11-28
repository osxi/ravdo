---
id: doc-cir-147
title: 'CIR-0147: RV-213: CONTRIBUTING names the configured test command'
type: other
created_date: '2026-11-28'
---

# CIR-0147: RV-213: CONTRIBUTING names the configured test command

Worker: claude haiku medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-213 · Decisions: None · Commits: 483f646

**Scope / outcome.** The Checks and CI section of CONTRIBUTING names `[commands] test` from
`ravdo.toml` (`python3 tests/run.py`), and says `check --full` runs `[commands] test_full`.

**Changes** (significant only). `CONTRIBUTING.md` (Checks and CI); `tests/test_readme.py` (a test
that the section names `[commands] test`).

**Verification** RED: `test_readme` failed before the doc edit. GREEN: `test_readme` under `--full`
OK. Fast `check --jobs 4`: `All checks passed. (359s)`. Not verified: hosted CI.

**Deviations.** Kept the e2e sentence (the install and upgrade e2e tests are not slow-marked); added
the `test_full` sentence; test placed in `test_readme.py`.

**Discoveries and limits.** The doc had drifted from `ravdo.toml` and nothing checked it. The test
holds the section to the configured command, not its full text.

**Follow-ups** (task ids). None.

## Implementation notes (worker)
Reachable from a fresh start: CONTRIBUTING is linked from the README, and `check` runs the command
it names.

## Integration notes (coordinator)
Merged with worker finish; check --full green (276s), first pass. Reachable: yes.
