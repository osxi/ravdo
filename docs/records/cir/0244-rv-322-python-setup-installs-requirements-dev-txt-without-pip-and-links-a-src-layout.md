---
id: doc-cir-244
title: 'CIR-0244: RV-322: Python setup installs requirements-dev.txt without pip and links a src layout'
type: other
created_date: '2026-12-22'
---

# CIR-0244: RV-322: Python setup installs requirements-dev.txt without pip and links a src layout

Title: RV-322: Python setup handles requirements-dev.txt in a venv without pip and links src

Status: worker implementation complete; coordinator integration pending. Tasks: RV-322, RV-329 (folded in). Related: CDR-0023, CDR-0026, CDR-0029, CIR-0225, CIR-0231. Commit: af58b81.

**Scope / outcome.** `ravdo setup` installs `requirements-dev.txt` in a venv without pip, and a src-layout project's package is importable afterward.

**Changes.** `python-tool`, `dev_deps.py`, tests, presets doc, changelog.

**Verification.** RED: 6 failures. GREEN: `test_preset_setup`, `test_python_preset`, `test_setup` under `test --full`; worker `check --jobs 4`: `All checks passed.` Not verified: a real package index, non-Linux, Python before 3.11, pytest.

**Deviations.** `pyproject.toml` runtime dependencies are not installed on this path.

**Discoveries and limits.** See presets.md, Known limitations.

**Follow-ups.** None.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (6c2043b): `check --full` passed, pushed, hosted CI passed. Worker claude sonnet
medium, first pass. Carries RV-329, folded in by RV-336. The coordinator added the Python before 3.11
limit to `presets.md`.

CDR candidate (extend CDR-0026 and CDR-0029 to `requirements-dev.txt`): waiting for the human, asked
2026-12-22. Both records stay as written until then. The point to weigh: uv does not read `pip.conf`,
so a private index named only there is not used and a public package of the same name could be picked.
