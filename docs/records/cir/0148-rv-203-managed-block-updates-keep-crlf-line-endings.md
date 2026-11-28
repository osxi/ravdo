---
id: doc-cir-148
title: 'CIR-0148: RV-203: managed block updates keep CRLF line endings'
type: other
created_date: '2026-11-28'
---

# CIR-0148: RV-203: managed block updates keep CRLF line endings

Worker: claude sonnet medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-203 · Decisions: None · Commits: bf37469

**Scope / outcome.** Writing a managed block keeps the line endings of `AGENTS.md`, `CLAUDE.md` and
`.gitignore`; bytes outside a refreshed block are unchanged.

**Changes** (significant only). `blocks.upsert` reads and writes without newline translation;
`tests/test_blocks.py` (four byte-level tests, one through `init.apply_blocks`); CHANGELOG.

**Verification** RED: 9 subtest failures in `test_blocks`. GREEN: 8 related modules under
`test --full` OK; fast `check --jobs 4`: `All checks passed. (326s)`. Not verified: a manual CLI
run, Windows, `core.autocrlf`, CR-only files.

**Deviations.** A replaced block follows its begin line's ending, so an LF block in a mixed file is
not rewritten; an appended block is CRLF when the file has any CRLF. The append path was fixed too.

**Discoveries and limits.** `blocks.remove` still writes LF. A non-UTF-8 block file raises (read in
code, not reproduced).

**Follow-ups** (task ids). CORE-081 (RV-233), CORE-082 (RV-234).

## Implementation notes (worker)
Reachable from a fresh start: `init` on an existing project and `upgrade` to a release with this
change write blocks through `blocks.upsert`.

## Integration notes (coordinator)
Merged with worker finish; check --full green (134s), first pass. Reviewed the `upsert` diff.
Reachable: yes. Follow-ups: RV-233 RV-234.
