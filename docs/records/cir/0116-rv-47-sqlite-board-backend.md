---
id: doc-cir-116
title: 'CIR-0116: RV-47: SQLite board backend'
type: other
created_date: '2026-11-26'
---

# CIR-0116: RV-47: SQLite board backend

**Scope / outcome.** Provider claude, model opus, effort medium. Bundled stdlib `sqlite` board backend. It has normalized tables, a versioned schema with a migration path, and an atomic create in one IMMEDIATE transaction. `export <dir>` and `import <dir>` round-trip the board through the flat-files layout using that backend's writer and reader. The bring-your-own-board guide now shows how to adapt it to Postgres.

**Changes** (significant only). New sqlite_board.py and the ravdo-board-sqlite plugin. flat_files.new_task is shared. plugins.md and bring-your-own-board.md are updated.

**Verification** Worker: RED captured; `check --jobs 4` All checks passed; `board conformance sqlite` 19 of 19; 7 board and install suites green under `--full`. Not verified: Windows, network filesystems, a real Postgres.

**Deviations.** Transaction-as-lock instead of the SDK lock. Export and import refuse a non-empty target. Import was added to make the round trip complete.

**Discoveries and limits.** A binary DB in git does not merge across worktrees. SDK boards don't advertise close-out paths (RV-151).

**Follow-ups** (task ids). None; RV-151 covers close-out paths.

## Implementation notes (worker)

## Integration notes (coordinator)
