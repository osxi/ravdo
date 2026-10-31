---
id: doc-cir-13
title: 'CIR-0013: RV-50: parity checklist against the source workflow'
type: other
created_date: '2026-10-31'
---

# CIR-0013: RV-50: parity checklist against the source workflow

Status: done 2026-10-31 · Tasks: RV-50 · Decisions: ADR-0007 · Commits: c4594b9

Provider and model: claude sonnet default.

**Scope / outcome.** Read-only audit of the source workflow's entry rules, commands and flags, board and records rules, worker launch and watch events, telemetry, process docs and lessons. Result: a checklist with no unmapped rows, a test that pins it, and five gap tasks.

**Changes.** `docs/process/parity-checklist.md`, `tests/test_parity_checklist.py`, tasks RV-80 to RV-84.

**Verification.** Test RED then GREEN; `.ravdo/ravdo check --jobs 4`: All checks passed. (74s). Leak check done by hand with a patterns file outside the repo.

**Not verified.** Automated leak check (RV-22); end-to-end behavior of each "done" row; behavior present only in the source's tests.

**Deviations.** Ran format and check with the main checkout's virtualenv on PATH because ruff was missing.

**Follow-ups.** RV-80, RV-81, RV-82, RV-83, RV-84.

## Integration notes (coordinator)

Full check passed after the merge; privacy scan clean. The task file conflicted because the claim and the worker's criteria edits touched the same frontmatter; took the worker's. Ruff was missing from PATH, so check ran with the repo .venv first.
