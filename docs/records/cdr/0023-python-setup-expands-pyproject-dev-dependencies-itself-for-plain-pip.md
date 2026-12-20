---
id: decision-cdr-23
title: 'CDR-0023: Python setup expands pyproject dev dependencies itself for plain pip'
date: '2026-12-20'
status: accepted
---

# CDR-0023: Python setup expands pyproject dev dependencies itself for plain pip

Status: accepted

**Context.** RV-172: in a virtual environment, `ravdo setup` installed nothing for a project with only `pyproject.toml` (no `uv.lock`, no `requirements-dev.txt`). The stock venv's pip 25.0.1 has no `--group`.
**Decision.** Setup reads `pyproject.toml` with `tomllib` in a preset helper (`dev_deps.py`). It installs the `dev` extra, the `dev` dependency group and the runtime dependencies with plain pip, and does not install the project itself. It refuses a requirement that has a `[tool.uv.sources]` entry. `uv.lock` and `requirements-dev.txt` keep precedence, and CDR-0007's venv-only rule stays.
**Consequences.** Only `dev` is read (not `test` or `[tool.uv] dev-dependencies`, RV-308). A src-layout project may not import without being installed (RV-309). A uv venv with no pip fails (RV-307). The interpreter needs Python 3.11+ for `tomllib`. ravdo owns the expansion. Alternatives not taken: `pip --group` (needs 25.1); `uv pip install --group`; `pip install -e .[dev]`; passing uv sources through.
**Links.** RV-172, CIR-0211, CDR-0007. Evidence: real pip 25.0.1 in a scratch venv with synthetic local wheels and `PIP_NO_INDEX`.
**Acceptance.** Accepted as built by the human 2026-12-20 (interactive decision during batch 10).
