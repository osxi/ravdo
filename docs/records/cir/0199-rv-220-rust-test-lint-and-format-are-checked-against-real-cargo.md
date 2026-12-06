---
id: doc-cir-199
title: 'CIR-0199: RV-220: Rust test, lint and format are checked against real Cargo'
type: other
created_date: '2026-12-06'
---

# CIR-0199: RV-220: Rust test, lint and format are checked against real Cargo

Worker: claude sonnet medium.

Status: done 2026-12-06 · Tasks: RV-220 · Decisions: CDR-0007 (applied) · Commits: 36a16b8

**Scope / outcome.** The `rust` preset's test, lint and format are checked against real Cargo: with a stale `Cargo.lock` in a single crate or at a workspace root, test and lint fail with `--locked` and the lock stays byte for byte unchanged; format leaves it unchanged.

**Changes** (significant only). `RustRealCargoTest` in `tests/test_preset_locked_commands.py` (offline, skipped without cargo). No preset change.

**Verification** Real Cargo 1.100.1. Mutation check: without `--locked` in `rust-tool`, 4 subtests fail. Worker `test --full`: 70 modules OK (489.5s); `check --jobs 4`: `All checks passed. (530s)`. RED not capturable (the behavior already existed). Not verified: other Cargo versions, macOS, online resolution.

**Deviations.** `cargo fmt` takes no `--locked` and never rewrote the lock, so the test only pins that it is unchanged.

**Discoveries and limits.** Without `--locked`, `cargo test` and `cargo clippy` rewrite a stale lock.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: test-only; the behavior is reached through `ravdo test|lint|format` in any Rust project.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Hosted CI passed. CDR candidates: none.
