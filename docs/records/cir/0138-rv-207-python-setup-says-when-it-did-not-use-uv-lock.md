---
id: doc-cir-138
title: 'CIR-0138: RV-207: Python setup says when it did not use uv.lock'
type: other
created_date: '2026-11-27'
---

# CIR-0138: RV-207: Python setup says when it did not use uv.lock

Worker: claude sonnet medium (as approved in the task); model claude-sonnet-5-5.

Status: done 2026-11-27 · Tasks: RV-207 · Decisions: CDR-0007 · Commits: c1db5b2

**Scope / outcome.** Python preset setup that falls back to pip because uv is missing now says
that `uv.lock` was not used.

**Changes.** One stderr note in `python-tool setup`; two tests; presets doc and CHANGELOG.

**Verification.** RED captured (no note). Preset suites with `--full`: `2 modules (full, 4 jobs)
in 36.0s: OK`; fast `check --jobs 4`: `All checks passed. (282s)`. Real pip run in a virtual
environment without uv printed the note and exited 0. Not verified: real package install, macOS.

**Deviations.** Note on stderr, before pip runs, so it also shows when pip fails.

**Discoveries and limits.** `test`, `lint`, `format`, `run` and `shot` still ignore `uv.lock`
without a note when uv is missing.

**Follow-ups.** PRE-029 (see handoff).

## Implementation notes (worker)

## Integration notes (coordinator)
Merged with worker finish; check --full green (291s), first pass. Reviewed: the note prints only when uv is missing (the uv branch execs first). Not verified: a real package install, macOS. Reachable from a fresh start via `.ravdo/ravdo setup` in a Python preset project without uv. Follow-up RV-215 (PRE-029).
