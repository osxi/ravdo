---
id: doc-cir-141
title: 'CIR-0141: RV-206: Python and Rust test, lint and run keep a committed lockfile unchanged'
type: other
created_date: '2026-11-27'
---

# CIR-0141: RV-206: Python and Rust test, lint and run keep a committed lockfile unchanged

Worker: claude sonnet medium (as approved in the task); model claude-sonnet-5-5.

Status: done 2026-11-27 · Tasks: RV-206 · Decisions: CDR-0007 · Commits: 2efbff9

**Scope / outcome.** A stale lockfile now fails preset `test`, `lint` and Python `run` and stays
unchanged.

**Changes.** `uv run --locked` in `python-tool`; `rust-tool test` and `lint` add `--locked` with
`Cargo.lock`; Rust preset commands call them; docs and CHANGELOG.

**Verification.** RED captured (lockfiles rewritten). `11 modules (full, 4 jobs) in 94.1s: OK`;
fast `check --jobs 4`: `All checks passed. (257s)`. Not verified: real Cargo, macOS, workspaces.

**Deviations.** Python `format` and `shot` unchanged; the Rust preset has no `run`.

**Discoveries and limits.** `uv run --locked` overrides `UV_FROZEN`; with `UV_NO_SYNC` a stale
lock does not fail the command.

**Follow-ups.** PRE-030, PRE-031, PRE-032 (see handoff).

## Implementation notes (worker)

## Integration notes (coordinator)
Merged with worker finish; check --full green, first pass. CDR candidate (--locked for test, lint and run) applies CDR-0007's no-rewrite rule; labeled review-debt for the human to judge the fail-on-stale consequence. Not verified: real Cargo, macOS, workspaces. Reachable: preset test, lint and run in a new project; existing Rust projects set the two command lines the presets doc names. Follow-ups: RV-219 RV-220 RV-221 .
