---
id: doc-cir-225
title: 'CIR-0225: RV-307: Python setup works in a venv without pip'
type: other
created_date: '2026-12-21'
---

# CIR-0225: RV-307: Python setup works in a venv without pip

Title: RV-307: Python setup works in a venv without pip

Worker: claude sonnet medium.

Status: done 2026-12-21 · Tasks: RV-307 · Decisions: CDR-0023, CDR-0007 (applied); CDR-0026 (proposed) · Commits: 439d3d8

**Scope / outcome.** `ravdo setup` installs a pyproject-only project's dev dependencies in a virtual environment without pip, such as one from `uv venv`.

**Changes** (significant only). `dev_deps.py` picks pip, or uv when the venv has no pip; tests; presets doc; CHANGELOG.

**Verification** RED: 2 failures (`No module named pip`). GREEN: `test_preset_setup`, `test_python_preset` under `test --full`. Worker `check --jobs 4`: `All checks passed.` Not verified: a real package index.

**Deviations.** `requirements-dev.txt` still needs pip.

**Discoveries and limits.** uv does not read pip's configuration.

**Follow-ups.** PRE-047 (RV-322).

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (11c7fe1): `check --full` `All checks passed. (587s)`, hosted CI passed. Worker claude sonnet medium, first pass, no corrections. Not verified: a real package index; pip configuration ignored on the uv path, so CDR-0026 is proposed and RV-307 carries review-debt. Reachable from a fresh start: `uv venv`, activate, `.ravdo/ravdo setup`.
