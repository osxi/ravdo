---
id: doc-cir-11
title: 'CIR-0011: RV-45: flat-files board backend'
type: other
created_date: '2026-10-30'
---

# CIR-0011: RV-45: flat-files board backend

Status: done 2026-10-30 · Tasks: RV-45 · Decisions: ADR-0006 · Commits: see the Merge RV-45 commit

**Scope / outcome.** Provider claude, model sonnet (standard tier), effort medium. Bundled zero-dependency `flat-files` board backend: one JSON file per task, atomic writes, locked create. `ravdo init --board-backend flat-files` gives a Node-free board.

**Changes** (significant only). New flat_files.py and the ravdo-board-flat-files plugin; plugins.md names it the minimal reference backend; check_backend probes from the nearest existing directory.

**Verification** Worker: RED captured; 239 tests OK; ruff was missing so its lint and format did not run. Coordinator: `check --full --jobs 4` All checks passed after the merge; `board conformance flat-files` 16 of 16 including concurrent creates. Not verified: the interactive prompt on a real terminal.

**Deviations.** JSON, not markdown. No drafts or archive. The worker stopped without the HANDOFF COMPLETE marker; the coordinator merged on the strength of the handoff body and its own check.

**Discoveries and limits.** Merge conflicted with RV-3 in install.py (backend prompt moved to init_questions); resolved in favor of RV-3 and the old choose_backend test was replaced.

**Follow-ups** (task ids). RV-77.

## Implementation notes (worker)

See the handoff summary.

## Integration notes (coordinator)

Merged with --no-ff after RV-3; one conflict resolved by the coordinator; check --full green.
