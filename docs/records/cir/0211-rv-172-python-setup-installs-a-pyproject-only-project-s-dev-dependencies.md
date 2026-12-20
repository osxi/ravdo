---
id: doc-cir-211
title: 'CIR-0211: RV-172: Python setup installs a pyproject-only project''s dev dependencies'
type: other
created_date: '2026-12-20'
---

# CIR-0211: RV-172: Python setup installs a pyproject-only project's dev dependencies

Worker: claude sonnet medium.

Status: done 2026-12-20 · Tasks: RV-172 · Decisions: CDR-0023, CDR-0007 (applied) · Commits: 04356f3, 3d4cb53

**Scope / outcome.** In a virtual environment, `ravdo setup` installs the declared `dev` extra or `dev` group (with runtime dependencies) of a project that has only `pyproject.toml`.

**Changes** (significant only). New preset helper `dev_deps.py`; `python-tool setup` calls it after the lockfile and requirements paths; tests in `test_preset_setup.py`; docs; CHANGELOG.

**Verification** RED: 5 failures, then 2 more after review fixes. GREEN: `test_preset_setup`, `test_python_preset` under `test --full`; the real-pip test ran with a scratch venv and local wheels. Worker `check --jobs 4`: `All checks passed.`; coordinator `check --full` green at merge. Not verified: a real package index, Python older than 3.11, a uv venv, src layout, dependencies needing build tools.

**Deviations.** Requirements expanded with `tomllib` instead of `pip --group` (CDR-0023, accepted by the human).

**Discoveries and limits.** A `dev` key elsewhere next to a dependency table starts the helper, which skips; on Python older than 3.11 that case exits 2.

**Follow-ups** (task ids). RV-307, RV-308, RV-309.

## Implementation notes (worker)

Reachable: `ravdo setup` in a Python project, with a venv active.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed.
