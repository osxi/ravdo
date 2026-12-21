---
id: doc-cir-231
title: 'CIR-0231: RV-309: Python setup makes a src-layout project importable'
type: other
created_date: '2026-12-21'
---

# CIR-0231: RV-309: Python setup makes a src-layout project importable

Title: RV-309: Python setup makes a src-layout project importable

Status: worker implementation complete; coordinator integration pending. Task: RV-309. Related: CIR-0211, CIR-0225, CIR-0228, CDR-0023, CDR-0026. Commit: 5e41460.

**Scope / outcome.** In a virtual environment, Python `setup` for a pyproject-only src-layout project makes its package importable without building it.

**Changes.** `.pth` writing in `dev_deps.py`, detection in `python-tool`, tests, preset docs, changelog. RV-307's uv fallback and RV-308's legacy dev-dependencies are unchanged.

**Verification.** RED: 4 failures. GREEN: `test_preset_setup`, `test_python_preset` under `test --full`; worker `check --jobs 4`: `All checks passed.` Not verified: a real package index, non-Linux, Python before 3.11, pytest.

**Deviations.** Runtime dependencies installed for src layouts without dev dependencies; such a project with a `[tool.uv.sources]` runtime dependency now fails instead of skipping.

**Follow-ups.** PRE-048 (RV-329, requirements-dev.txt path). Decisions: CDR-0029 (accepted).

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (f32e268): `check --full` `All checks passed. (360s)`, hosted CI passed. Worker claude sonnet medium, first pass. The human accepted the `.pth` approach before merge (CDR-0029). Follow-up RV-329 (PRE-048). Not verified: a real package index, non-Linux, Python before 3.11, a pytest-configured src project.
