---
id: doc-cir-150
title: 'CIR-0150: RV-233: removing a managed block keeps CRLF line endings'
type: other
created_date: '2026-11-28'
---

# CIR-0150: RV-233: removing a managed block keeps CRLF line endings

Worker: codex gpt-6.1-sol medium (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-233 · Decisions: None · Commits: c25ae9d

**Scope / outcome.** Removing a managed block keeps every remaining byte of the file, including
CRLF line endings, surrounding blank lines and a missing final newline. A file left with only its
header is still deleted.

**Changes** (significant only). `blocks.remove` decodes and encodes without newline translation
and removes only the block and its own line ending; byte-level tests in `tests/test_blocks.py`;
the `upgrade --sync-agents` regression in `tests/test_upgrade.py` asserts exact CRLF bytes;
CHANGELOG.

**Verification** RED: four byte-comparison subtests in `test_blocks`, one test in `test_upgrade`.
GREEN: both modules under `test --full`; worker `check --jobs 4`: `All checks passed. (278s)`;
coordinator `check --full`: `All checks passed. (146s)`. Not verified: Windows, `core.autocrlf`.

**Deviations.** Blank lines around a removed block are no longer trimmed, in LF files too, so the
remaining bytes stay identical.

**Discoveries and limits.** Non-UTF-8 block files remain RV-234.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Reachable through `upgrade --sync-agents` after dropping claude from `[project] agents`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed.
