---
id: decision-cdr-26
title: 'CDR-0026: Python setup installs with uv into a virtual environment that has no pip'
date: '2026-12-21'
status: proposed
---

# CDR-0026: Python setup installs with uv into a virtual environment that has no pip

Status: proposed

**Context.** RV-307: `uv venv` creates a virtual environment without pip, so Python `setup` for a pyproject-only project failed there with `No module named pip`. CDR-0023 recorded that as a known failure.
**Decision.** When the active virtual environment has no pip, `dev_deps.py` passes ravdo's own expanded requirements and extra args to `uv pip install --python <venv interpreter>`. With pip, or outside a virtual environment, the pip command is unchanged (CDR-0007), and with neither pip nor uv setup exits 2 with a message. uv gets the expanded list, not `--group`, so this is not CDR-0023's rejected alternative.
**Consequences.** Retires CDR-0023's "a uv venv with no pip fails". On this path pip's configuration (`pip.conf`, `PIP_*`) is not read: a project that names a private index only there gets uv's default index, where a same-named public package could be picked. pip-only options passed through `ravdo setup` may be rejected by uv. `requirements-dev.txt` still needs pip (PRE-047). Alternatives not taken: bootstrap pip with `ensurepip` (changes the user's venv); keep failing.
**Links.** RV-307, CIR-0225, CDR-0023, CDR-0007. Evidence: a real uv 0.13.10 venv, synthetic wheels, `--no-index --find-links`, `UV_OFFLINE=1`.
**Acceptance.** Pending human review; record the date, evidence and linked task outcome here.
