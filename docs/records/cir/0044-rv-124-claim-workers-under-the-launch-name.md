---
id: doc-cir-44
title: 'CIR-0044: RV-124 Claim workers under the launch name'
type: other
created_date: '2026-11-08'
---

# CIR-0044: RV-124 Claim workers under the launch name

Status: done 2026-11-08 · Tasks: RV-124 · Decisions: none · Commits: merge of feat/rv-124-claim-name (6b2f97e)

**Scope / outcome.** delegation.md gains "Claiming after launch": claim after `worker launch` returns by running the printed `claim on` line; the assignee is `@<prefix><N>`, or `@<AGENT_NAME>` when set. A mismatched assignee is documented as not flagged, with the reason (AC #2, doc route).

**Changes** (significant only). framework/docs/process/delegation.md; tests/test_process_docs.py (one doc test).

**Verification** RED then GREEN on the doc test; worker check green (25s); check --full green (45s) after merge. Wave 1 itself was claimed this way (d677844). Not verified: a check that flags a mismatch (none exists by design).

**Deviations.** A doc test was added to a doc-only slice, to keep TDD.

**Discoveries and limits.** No ravdo command reads a task's assignee, so a wrong one only mislabels the board.

**Follow-ups** (task ids). The RV-122 doc note (launch from a worker-focused workspace resolves the main one) is added to RV-122's integration. A board mismatch check is not filed; revisit if it recurs.

## Implementation notes (worker)

Worker: claude haiku medium; accepted first pass.

## Integration notes (coordinator)

CDR candidates: doc route for AC #2; not promoted (small, reversible).
