---
id: doc-cir-132
title: 'CIR-0132: RV-190: Python and Rust setup keep a committed lockfile unchanged'
type: other
created_date: '2026-11-26'
---

# CIR-0132: RV-190: Python and Rust setup keep a committed lockfile unchanged

Worker: claude sonnet medium (as approved in the task); model claude-sonnet-5-5.

Status: done 2026-11-26 · Tasks: RV-190 · Decisions: CDR-0007 · Commits: 4abe3f7

**Scope / outcome.** Python and Rust preset setup use locked mode when a lockfile exists, so a stale one fails and is not rewritten.

**Changes.** `uv sync --locked` in `python-tool`; new `rust-tool setup` adds `--locked` with `Cargo.lock` and is the Rust preset's default; docs and CHANGELOG.

**Verification.** RED captured (stale uv setup exited 0). `6 modules (full, 4 jobs) in 82.8s: OK`; fast `check --jobs 4`: `All checks passed. (279s)`. Real uv covered by a test. Not verified: real Cargo, macOS, workspaces.

**Deviations.** pip fallback without uv is unchanged; `setup --frozen` conflicts with `--locked` in uv.

**Discoveries and limits.** `uv sync --frozen` exits 0 on a stale lock. `uv run` rewrites a stale lock, so preset `test` can still change it.

**Follow-ups.** RV-206 (PRE-025), RV-207 (PRE-026, needs-decision), RV-208 (PRE-027), RV-209 (PRE-028).

## Implementation notes (worker)
Reachable from a fresh start: `ravdo setup` in a Python project with uv.lock, or a Rust project from the preset (existing Rust projects keep `cargo fetch` until they take the new setup line).

## Integration notes (coordinator)
CDR candidate (locked mode whenever the lockfile is in the root) dismissed: it applies CDR-0007's amendment that setup never rewrites a committed lockfile. Merged by hand (the human's uncommitted Groma edits); check --full green (202s).
