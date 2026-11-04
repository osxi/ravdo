---
id: doc-cir-31
title: 'CIR-0031: RV-97 records sync --check finalizes status changes'
type: other
created_date: '2026-11-04'
---

# CIR-0031: RV-97 records sync --check finalizes status changes

Status: done 2026-11-04 · Tasks: RV-97 · Decisions: None · Commits: merge of feat/rv-97-status-index

**Scope / outcome.** A coordinator finalizes an approved record status edit with `records sync --check`, which refreshes the index and board projection and then validates, so workers no longer hand-run `records sync`.

**Changes** (significant only). records.py and cli.py (`sync --check` composes sync and validation), decisions.md and records.md (the single documented step), tests for ADR/CDR acceptance and a custom store.

**Verification** check --full green (48s) after merge. Not verified: acceptance on real records. Worker: codex gpt-6.1-sol medium.

**Deviations.** Documented single step instead of a new accept command; the records profile has no update verb.

**Discoveries and limits.** The command checks status consistency only; it does not grant human acceptance. The worker ran ruff from another worker's /tmp tools dir, so lint ran from a stale tool path.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Existing read-only `records check` behavior is preserved.

## Integration notes (coordinator)

Merge conflicted on the task file as usual; kept the worker frontmatter.
