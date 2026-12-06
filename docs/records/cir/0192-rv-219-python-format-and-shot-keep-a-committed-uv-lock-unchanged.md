---
id: doc-cir-192
title: 'CIR-0192: RV-219: Python format and shot keep a committed uv.lock unchanged'
type: other
created_date: '2026-12-05'
---

# CIR-0192: RV-219: Python format and shot keep a committed uv.lock unchanged

Worker: claude sonnet medium.

Status: done 2026-12-05 · Tasks: RV-219 · Decisions: CDR-0007 (applied) · Commits: e402606

**Scope / outcome.** With a stale `uv.lock`, the `python` preset's `format` and `shot` fail with uv's `--locked` message and leave the file byte for byte unchanged; before, uv could rewrite it.

**Changes** (significant only). `python-tool`: `format` and `shot` run `uv run --locked`, like `test`, `lint` and `run`. Test, `presets.md`, CHANGELOG.

**Verification** RED: 2 subtest failures (format, shot), then OK with real uv offline. Worker `test --full`: 70 modules OK (476.3s); `check --jobs 4`: `All checks passed. (451s)`. Not verified: a uv workspace member.

**Deviations.** `--locked` (fail on stale) rather than `--frozen` (run on the stale lock), consistent with CIR-0141: `format` and `shot` now fail until `uv lock` runs.

**Discoveries and limits.** `shot` merges stderr into its output file, so uv's error appears on stdout.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable: any Python-preset project with a `uv.lock` and uv, through `ravdo format` and `ravdo shot`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. Hosted CI passed. CDR candidates: none.
