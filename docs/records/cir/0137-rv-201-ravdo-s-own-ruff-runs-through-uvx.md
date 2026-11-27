---
id: doc-cir-137
title: 'CIR-0137: RV-201: ravdo''s own ruff runs through uvx'
type: other
created_date: '2026-11-26'
---

# CIR-0137: RV-201: ravdo's own ruff runs through uvx

**Scope / outcome.** ravdo's own `format` and `lint` run ruff 0.14.3 through `uvx`; no pip ruff
or asdf shim is needed. Consuming projects never need uv and the runtime stays stdlib-only.

**Changes** (significant only). `ravdo.toml` commands; `requirements-dev.txt` removed; new
`CREDITS.md`; doctor's setup hint fires only for `-m ruff` commands and the self-mode ruff line
is gone; CI installs uv 0.13.10.

**Verification** RED captured, then focused tests OK; `test --full --jobs 4` 68 modules OK
(before the review fixes; doctor suites rerun after); `check --jobs 4` All checks passed;
format, lint, setup and doctor run without asdf shims. Not verified: Codex sandbox, uncached
download, CI run.

**Deviations.** `setup` warms the uv cache. Review kept the RV-119 setup hint, narrowed to
`-m ruff`.

**Discoveries and limits.** `uvx` fails on a read-only cache even when the tool is cached.

**Follow-ups.** RV-214 (EN-010: Codex workers and the uv cache). DOC-002 was already RV-213.

## Implementation notes (worker)
Reachable from a fresh start: `ravdo setup`, `format` and `lint` run `uvx ruff@0.14.3` (needs uv on PATH).

## Integration notes (coordinator)
One correction round: the worker first removed doctor's setup hint (RV-119); restored for commands that run ruff as a module, so the CDR candidate is moot. After merge, check --full without asdf shims failed two test_python_preset tests that relied on a ruff on PATH (CI would have too); the coordinator made them declare `[tool.ruff]` (1587a86). check --full then green (116s) with no asdf shims on PATH.
