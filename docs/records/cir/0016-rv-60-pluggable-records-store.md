---
id: doc-cir-16
title: 'CIR-0016: RV-60: pluggable records store'
type: other
created_date: '2026-10-31'
---

# CIR-0016: RV-60: pluggable records store

Status: done 2026-10-31 · Tasks: RV-60 · Decisions: ADR-0007 · Commits: see the Merge RV-60 commit (7e2e4ef)

Provider and model: codex gpt-6.1-sol high, then claude sonnet high.

**Scope / outcome.** Provider claude, model sonnet (takeover of a Codex draft). ADR-0007's records profile is implemented: `list/get/create/validate/sync`, selector `[records] store`, Markdown bundled, conformance via `ravdo records conformance`.

**Changes.** records_store, recordshape, markdown_records, records_views, records_conformance, a bundled executable, synthetic BYO fixture; callers (new/sync/check/ready/init/install/doctor/docs-budget) route through the store.

**Verification.** Full tests 332 OK after the merge; conformance 14 of 14 for Markdown and the synthetic store; check line in the Verification section.

**Deviations.** Pathless views are disposable and gitignored; untitled Markdown files leave the CIR budget.

**Follow-ups.** See the Follow-ups section.

## Integration notes (coordinator)

Started on Codex, which hit its usage limit with the work uncommitted; the human asked for Sonnet at high effort to take over. Checkpoint 2ecde21 was reviewed, extended and fixed (docs budget read the Markdown layout directly). Full check passed (183s); privacy scan and records check clean.
