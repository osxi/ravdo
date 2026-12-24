---
id: decision-cdr-29
title: 'CDR-0029: Python setup makes src importable with a .pth file in the active virtual environment'
date: '2026-12-21'
status: accepted
---

# CDR-0029: Python setup makes src importable with a .pth file in the active virtual environment

Status: accepted

**Context.** RV-309: after `ravdo setup`, the tests of a pyproject-only src-layout project could not import its package, because setup does not build or install the project (CDR-0023).
**Decision.** `dev_deps.py` writes `_ravdo_src_<name>.pth`, holding the absolute path of `src/`, into the active virtual environment's site-packages, on the pip and uv paths. A src layout means a `[project]` table and `.py` files at most one folder below `src/`. A src-layout project's runtime dependencies are installed even with nothing dev declared. Outside a virtual environment nothing is written.
**Consequences.** Retires CDR-0023's caveat that a src-layout project may not import. No distribution metadata or entry points; the `.pth` goes stale if the project moves; projects that share a venv and a name overwrite each other's file; the `.pth` is written before the install and stays if it fails. A src project whose runtime dependency has a `[tool.uv.sources]` entry now exits 2 ("run `uv lock`") instead of skipping. `requirements-dev.txt` projects are not covered (RV-329). Alternatives not taken: `pip install -e .` (needs a build backend, possibly from an index; rejected in CDR-0023); `PYTHONPATH` in `test` (misses tools run outside `ravdo test`).
**Links.** RV-309, CIR-0231, CDR-0023, CDR-0026, RV-329. Evidence: a real venv and a real uv venv with synthetic local wheels.
**Update 2026-12-22.** RV-322 (CIR-0244) extends the decision to projects with a `requirements-dev.txt`, accepted by the human: their src layout gets the `.pth` file too, but no runtime dependencies from `pyproject.toml`. This retires "`requirements-dev.txt` projects are not covered (RV-329)".
**Update 2026-12-23.** RV-380 amends the decision, approved by the human before the work: worktrees that share a virtual environment imported each other's code. `python-tool` now also puts its own checkout's `src/` first on `PYTHONPATH` for `test`, `run` and `shot` without uv, and `setup` in a linked git worktree leaves a `.pth` file alone while it names another existing checkout. The `.pth` file stays for tools run outside those commands. `src/` now comes before an installed copy of the project and the standard library.
**Acceptance.** Accepted as built by the human 2026-12-21 (interactive decision during batch 12, before merge). RV-309 merged with check --full and CI green (CIR-0231).
