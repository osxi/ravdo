---
id: doc-cir-246
title: 'CIR-0246: RV-341: contributor docs for the public flip'
type: other
created_date: '2026-12-22'
---

# CIR-0246: RV-341: contributor docs for the public flip

Title: Contributor docs for the public flip

Status: done 2026-12-22 · Tasks: RV-341 · Decisions: ADR-0008 · Commits: d62f8a1

**Scope / outcome.** A newcomer can contribute from a fork without Herdr or asdf.

**Changes** (significant only). CONTRIBUTING fork flow and setup; CREDITS adds Backlog.md; the vision lists ravdo's network calls; the README says Herdr is required for now; `tests/test_readme.py` holds these statements.

**Verification.** RED: four new tests failed. Then `check --jobs 4`: `All checks passed. (660s)`. Not verified: `check --full`, the no-asdf setup on a clean machine, GitHub rendering.

**Deviations.** As listed above.

**Discoveries and limits.** The README wording needs revisiting when the headless launcher lands.

**Follow-ups** (task ids). None new; RV-346 is already on the board.

## Implementation notes (worker)
The vision's "Herdr worktrees optional" stays: `delegation.md` documents a manual workflow without Herdr.

## Integration notes (coordinator)

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (2e576da): `check --full` `All checks passed. (342s)`, pushed, hosted CI
passed. Worker claude sonnet medium, first pass. Criterion #4 is met in the README itself, since RV-321
was already merged. No CDR candidates, no follow-ups. Not verified: setup without asdf on a clean machine.
