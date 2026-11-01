---
id: doc-cir-20
title: 'CIR-0020: RV-4: ravdo upgrade'
type: other
created_date: '2026-11-01'
---

# CIR-0020: RV-4: ravdo upgrade

Status: done 2026-11-01 · Tasks: RV-4, RV-101 · Decisions: none · Commits: see the Merge RV-4 commit

Provider and model: claude opus medium.

**Scope / outcome.** `ravdo upgrade [--check] [--to vX] [--from path|url] [--force]`. The installed copy only fetches the target release (shallow clone of the newest or named tag, or a local path); the target release then runs the upgrade itself, so templates, VERSION, migrations and changelog come from one tree. It refuses a downgrade and a dirty tree, lists managed files whose hash differs from the lock (`--force` overrides), replaces `.ravdo/`, refreshes managed blocks, runs RV-101's `migrations.run`, rewrites the lock, prints changelog entries and commits `Upgrade ravdo vA -> vB`. `--check` changes nothing. Self mode prints `self-hosted: nothing to upgrade`.

**Changes.** framework/lib/ravdo/upgrade.py, a dispatch builtin and usage line, tests/test_upgrade.py (9 tests, e2e from a v0.1.0 fixture to v0.1.1 with one migration). README Upgrade section written by the coordinator after the merge.

**Verification.** `check --full` result on the merge is in the task notes. Not verified: a non-file git URL, choosing the highest of several tags, upgrading from a release that predates the command (v0.1.0 is the first).

**Deviations.** Hand-over to the target release instead of the installed copy doing the work. A `local` lock source needs `--from`. `--check` does not need a clean tree; `--force` does not bypass the clean-tree check.

**Discoveries and limits.** Edits to managed files are detected through the hash only once committed.

**Follow-ups.** An e2e test with two tags upgrades to the higher one (filed below); RV-100 is the human upgrade check.

## Integration notes (coordinator)

Worker rebased onto main after RV-101 merged; clean merge, no conflicts. Opus at medium effort was enough for the size-L task after the split.
