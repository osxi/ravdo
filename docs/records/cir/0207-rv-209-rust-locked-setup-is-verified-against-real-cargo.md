---
id: doc-cir-207
title: 'CIR-0207: RV-209: Rust locked setup is verified against real Cargo'
type: other
created_date: '2026-12-19'
---

# CIR-0207: RV-209: Rust locked setup is verified against real Cargo

Worker: claude sonnet medium.

Status: done 2026-12-19 · Tasks: RV-209 · Decisions: CDR-0007 (applied) · Commits: 3077591

**Scope / outcome.** Real Cargo confirms that `rust-tool setup` on a stale `Cargo.lock` exits nonzero and leaves the lock byte for byte unchanged, for a single crate and from a workspace member.

**Changes** (significant only). `setup` added to `RustRealCargoTest` in `test_preset_locked_commands.py` (offline, skipped without cargo). No preset change.

**Verification** Real Cargo 1.100.1, offline. RED not capturable (the behavior existed); mutation check instead: without `--locked` for `setup`, both setup subtests fail. Worker `test --full`: 71 modules OK; `check --jobs 4`: `All checks passed.` (the first run failed one unrelated test). Coordinator `check --full` green at merge. Not verified: other Cargo versions, macOS, online resolution.

**Deviations.** Extended the existing test; no CHANGELOG entry (test-only).

**Discoveries and limits.** Without `--locked`, `cargo fetch` rewrites a stale lock. `test_install`'s stopped-git lock test failed once under load (RV-304; RV-253's worker saw it too).

**Follow-ups** (task ids). RV-304.

## Implementation notes (worker)

Reachable: test-only; the behavior is reached through `ravdo setup` in any Rust project.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed.
