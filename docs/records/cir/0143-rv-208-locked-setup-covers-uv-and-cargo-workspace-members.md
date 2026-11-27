---
id: doc-cir-143
title: 'CIR-0143: RV-208: locked setup covers uv and Cargo workspace members'
type: other
created_date: '2026-11-27'
---

# CIR-0143: RV-208: locked setup covers uv and Cargo workspace members

Status: done <date> · Tasks: RV-208 · Decisions: CDR-0007 · Commits: 91c8965

**Scope / outcome.** Python and Rust preset `setup` in a workspace member uses the root lockfile in locked mode, so a stale one fails and stays unchanged.

**Changes.** `python-tool` asks `uv workspace dir`, `rust-tool` asks `cargo locate-project --workspace`, both only in `setup` without a local lockfile; docs and CHANGELOG.

**Verification.** RED captured (uv member skipped setup; Cargo stub member rewrote the lock). Full preset and install suites OK; fast `check --jobs 4`: `All checks passed. (345s)`. Not verified: real Cargo, other uv versions, macOS.

**Deviations.** Setup only (RV-221 has test, lint, run). Silent fallback when the root cannot be determined. A Python member with `requirements-dev.txt` now uses uv.

**Discoveries and limits.** Without a local `pyproject.toml`, `uv workspace dir` answers for a project above. `init` refuses a folder inside a git repository, so a monorepo member cannot get its own install.

**Follow-ups.** PRE-033, PRE-034, PRE-035 (see handoff); RV-209 for real Cargo.

## Implementation notes (worker)

## Integration notes (coordinator)

## Implementation notes (worker)

## Integration notes (coordinator)
Merged with worker finish; check --full green, first pass. CDR candidate (ask uv/Cargo for the workspace root, fall back to the earlier behavior) kept: it fails open to the pre-change behavior, inside the task. Not verified: real Cargo (stub only), other uv versions, macOS. Reachable: ravdo setup in a uv or Cargo workspace member. Follow-ups: RV-225 RV-226 RV-227 .
