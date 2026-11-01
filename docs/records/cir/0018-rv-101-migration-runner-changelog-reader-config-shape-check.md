---
id: doc-cir-18
title: 'CIR-0018: RV-101: migration runner, changelog reader, config shape check'
type: other
created_date: '2026-11-01'
---

# CIR-0018: RV-101: migration runner, changelog reader, config shape check

Status: done 2026-11-01 · Tasks: RV-101 (split from RV-4) · Decisions: none · Commits: see the Merge RV-101 commit

Provider and model: claude sonnet medium.

**Scope / outcome.** `migrations.pending/run` (migrations in `<root>/migrations/NNNN_slug.py` with `VERSION` and idempotent `apply`), `changelog.entries`, a shared `versions` helper, and a ravdo.toml shape snapshot with a unit test that fails on an unannounced shape change. RV-4 wires these into `ravdo upgrade`.

**Changes.** versions, migrations, changelog, config_shape modules; framework/data/config_shape.json; framework/CHANGELOG.md (0.0.1); tests/test_migrations.py (16 tests). cli.py and lock.py untouched, as the contract required.

**Verification.** `check --full` green after the merge (113s).

**Deviations.** CHANGELOG lives at framework/CHANGELOG.md. Shape means dotted key paths of the config defaults; value changes are not shape changes. The shape check is a unit test, not a separate check job.

**Discoveries and limits.** No state file: version bounds give run-once and idempotent `apply` makes re-runs safe.

**Follow-ups.** RV-4 calls the runner and prints entries; at release (RV-26) refresh config_shape.json and the CHANGELOG.

## Integration notes (coordinator)

Clean merge, no conflicts. RV-4's worker was told to rebase onto main to pick up the modules.
