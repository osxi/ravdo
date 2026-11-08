---
id: doc-cir-41
title: 'CIR-0041: RV-119 ravdo setup and the Python guard'
type: other
created_date: '2026-11-08'
---

# CIR-0041: RV-119 ravdo setup and the Python guard

Status: done 2026-11-08 · Tasks: RV-119, RV-114 · Decisions: None · Commits: merge of feat/rv-119-setup

**Scope / outcome.** `.ravdo/ravdo setup` runs `[commands].setup` (this repo: `asdf install` plus requirements-dev.txt), so a fresh checkout or worktree gets pinned Python and ruff in one step. The launcher stops on Python older than 3.11 with a version message instead of a tomllib traceback. Doctor prints `fix: .ravdo/ravdo setup` when setup is configured and ruff is missing. Folds in RV-114.

**Changes** (significant only). framework/ravdo (version guard, 3.6-compatible), dispatch.py (`setup` passthrough), cli.py usage line, doctor.py (`setup_hint`), ravdo.toml, CONTRIBUTING.md first-run steps, README pointer, tests/test_setup.py.

**Verification** RED then GREEN on test_setup (13 tests, including a real Python 3.9 interpreter); check --full green (44s) after merge. Not verified: the install path on a truly fresh machine (tools were already installed), the `asdf plugin add` steps, mise. Worker: claude sonnet high; accepted first pass.

**Deviations.** dispatch.py edited (outside the ownership note, needed to register `setup`). `setup` is not in config.DEFAULTS, so no config migration. The doctor hint does not change doctor's exit status.

**Discoveries and limits.** On a 3.9 machine `asdf install` must run before `setup`, since the guard stops first; CONTRIBUTING says so.

**Follow-ups** (task ids). RV-120 (preset setup defaults).

## Implementation notes (worker)

## Integration notes (coordinator)

CDR candidates: none.
