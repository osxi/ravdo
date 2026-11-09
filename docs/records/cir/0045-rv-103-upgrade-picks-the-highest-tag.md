---
id: doc-cir-45
title: 'CIR-0045: RV-103 Upgrade picks the highest tag'
type: other
created_date: '2026-11-08'
---

# CIR-0045: RV-103 Upgrade picks the highest tag

Status: done 2026-11-08 · Tasks: RV-103 · Decisions: none · Commits: merge of feat/rv-103-highest-tag

**Scope / outcome.** An e2e test proves `ravdo upgrade` with no `--to` installs the highest of several tags (v0.1.1 and v0.1.2 present: installs v0.1.2). `upgrade.py` was already correct.

**Changes** (significant only). tests/test_upgrade.py (one e2e test).

**Verification** RED by mutation only (`max` to `min` in `newest_tag` failed the test as expected, then reverted); the original code passed. Worker check green (39s), test --full green; `worker finish` check --full green (44s), then pushed.

**Deviations.** Test only, no fix needed.

**Discoveries and limits.** The test cannot tell numeric from lexicographic ordering (v0.1.9 vs v0.1.10); `versions.parse` is numeric by design, so no task filed.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude sonnet high; accepted first pass.

## Integration notes (coordinator)

CDR candidates: none.
