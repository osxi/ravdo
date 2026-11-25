---
id: doc-cir-83
title: 'CIR-0083: Python CLI preset'
type: other
created_date: '2026-11-24'
---

# CIR-0083: Python CLI preset

Status: done 2026-11-24 · Tasks: RV-19 · Decisions: CDR-0002 · Commits: b94bbb6, 6f51427, 79ddb82

**Scope / outcome.** A `python` preset. Its commands go through `.ravdo/presets/python/python-tool`. `test` uses pytest when the project configures it, else `unittest discover`. `lint`/`format` use ruff when it's configured or on PATH, and otherwise skip with a message. With `uv.lock` and uv present, commands run under `uv run`. `run` and `shot` take the command from `PYTHON_CLI`, and `shot` captures its output to `reports/shot/output.txt`.

**Changes** (significant only). framework/presets/python.toml, framework/presets/python/python-tool, presets.md, tests/fixtures/presets/python/, tests/test_python_preset.py.

**Verification** Tests written first, using a dry-run mode and controlled PATHs. `worker finish`: `check --full` All checks passed (102s). Coordinator ran the real helper on installs of the fixture. Round 1 found `exec: python: not found` (exit 127) on a python3-only machine, and ruff ran unconditionally. After the fixes, a unittest copy passed `check`, lint skipped cleanly and `shot` captured output. A copy that configures pytest and ruff fails `check` when they aren't installed, which is correct. Not verified: real pytest, ruff or uv runs, since none is installed here.

**Deviations.** Detection happens when the helper runs, not at install. `run`/`shot` need `PYTHON_CLI`. Adds roadmap categories CLI, EN, DOC.

**Discoveries and limits.** The worker's dry-run tests couldn't catch the missing-`python` bug; only running the installed helper did.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 1 (interpreter choice and ruff detection). Reachable: yes, via `ravdo init --preset python`.
