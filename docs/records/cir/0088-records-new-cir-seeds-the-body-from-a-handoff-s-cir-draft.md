---
id: doc-cir-88
title: 'CIR-0088: records new cir seeds the body from a handoff''s CIR draft'
type: other
created_date: '2026-11-25'
---

# CIR-0088: records new cir seeds the body from a handoff's CIR draft

Status: done 2026-11-25 · Tasks: RV-139 · Decisions: none · Commits: 8cdc931

**Scope / outcome.** `records new cir "Title" --from-handoff <file>` creates the CIR with the handoff's `## CIR draft` as its body.

**Changes** (significant only). `brief.handoff_section` (shared with RV-140), `--from-handoff` in `records.py`, docs.

**Verification** RED captured; touched suites pass under `--full`; `check --jobs 4`: All checks passed. `worker finish`: `check --full` All checks passed (155s). The coordinator wrote this CIR with the new flag from the real handoff. Not verified: BYO records stores.

**Deviations.** Body stored verbatim (no title heading) because store conformance needs an unchanged round trip.

**Discoveries and limits.** The record heading is missing from seeded CIRs.

**Follow-ups** (task ids). RV-163.

## Implementation notes (worker)

Worker: claude sonnet effort medium (batch 2026-11-25, wave 1).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, `records new cir "Title" --from-handoff reports/<handoff>.md`. The heading and these notes sections were added by hand (RV-163).
