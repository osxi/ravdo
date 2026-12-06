---
id: doc-cir-194
title: 'CIR-0194: RV-221: locked test, lint and run cover uv and Cargo workspace members'
type: other
created_date: '2026-12-06'
---

# CIR-0194: RV-221: locked test, lint and run cover uv and Cargo workspace members

Worker: claude sonnet medium.

Status: done 2026-12-06 · Tasks: RV-221 · Decisions: CDR-0007 (applied) · Commits: 55146bc

**Scope / outcome.** In a uv or Cargo workspace member whose lockfile is at the workspace root, the `python` preset's test, lint, format, run and shot and the `rust` preset's test and lint run locked, so a stale root lockfile fails them and stays byte for byte unchanged; before, only `setup` looked at the root.

**Changes** (significant only). `python-tool`: `in_locked_workspace` (uv workspace dir) now picks uv for every command but setup's own path. `rust-tool`: the `cargo locate-project --workspace` lookup applies to test and lint. Tests, `presets.md`, CHANGELOG.

**Verification** RED: 7 subtest failures. Worker `test --full` of 5 modules OK (152.8s, real uv); `check --jobs 4`: `All checks passed. (336s)`. Coordinator: real Cargo 1.100.1, member of a two-crate workspace with a stale root `Cargo.lock`: test and lint exit 101 with `cannot update the lock file ... because --locked was passed`, lock unchanged (sha1 check). Not verified: other uv versions, macOS.

**Deviations.** Python format and shot covered too, consistent with CIR-0192. When the root cannot be found, the command runs unlocked silently, as in RV-208.

**Discoveries and limits.** None.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: any uv or Cargo workspace member using the preset, through `ravdo test|lint|run` (and Python format, shot).

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Hosted CI passed. The worker used a stub Cargo; the coordinator ran the real-Cargo member case above. CDR candidates: none.
