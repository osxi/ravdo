---
id: doc-cir-81
title: 'CIR-0081: Install asks the licensing questions and writes CREDITS.md'
type: other
created_date: '2026-11-24'
---

# CIR-0081: Install asks the licensing questions and writes CREDITS.md

Status: done 2026-11-24 · Tasks: RV-54 · Decisions: none · Commits: 912528c, 6b1216a

**Scope / outcome.** `ravdo init` asks for the licensing mode, whether `check` runs the licensing step, and the allowlist (`--license`, `--license-check yes|no`, `--allowlist A,B`; `--yes` takes the defaults). It writes all three into `[licensing]` and creates a starter `CREDITS.md` if there isn't one.

**Changes** (significant only). framework/lib/ravdo/init_questions.py, install.py, cli.py (usage), licensing.md ("At install"), tests/test_init_questions.py, tests/test_install.py.

**Verification** Mocked-input tests. `worker finish`: `check --full` All checks passed (213s). Coordinator: a `--yes` install into a scratch repo wrote the default block and CREDITS.md. A `--license-check yes --allowlist mit,isc` install ran `check` and its licensing step passed. Not verified: an interactive TTY session.

**Deviations.** The check defaults to off, matching the framework default. Two prompts were added. An existing CREDITS.md is kept.

**Discoveries and limits.** The default allowlist is defined in init_questions.py as well as in config defaults. Names off the known list are stored as typed (e.g. `isc`); the check compares case-insensitively.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, on every `ravdo init` and `install.sh`.
