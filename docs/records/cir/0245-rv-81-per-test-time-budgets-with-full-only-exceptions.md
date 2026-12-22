---
id: doc-cir-245
title: 'CIR-0245: RV-81: per-test time budgets with full-only exceptions'
type: other
created_date: '2026-12-22'
---

# CIR-0245: RV-81: per-test time budgets with full-only exceptions

Status: done 2026-12-22 · Tasks: RV-81 · Decisions: none · Commits: e9ccda8

**Scope / outcome.** `[check.time_budget]` (off by default) caps each fast-tier test and takes reasoned full-only exceptions.

**Changes** (significant only). New `time_budgets.py`, hooks in `check.py`, key `check.time_budget`, flag `check --no-time-budgets`, a two-variable contract for the test command, docs.

**Verification** (commands and real results; not verified: a real test runner, `check --full`, external check runner, macOS, Windows). Targeted full suites OK; fast check `All checks passed. (440s)`. RED redone after the commit against the old `check.py`: 30 failures.

**Deviations.** ravdo does not time tests itself; the test command reports times. Only the `test` job is budgeted. Shape snapshot updated without a migration.

**Discoveries and limits.** No preset keeps the contract yet, so setting the key without one fails the check. A busy machine can fail a test on two runs in a row. Recorded times are not yet used for sharding.

**Follow-ups** Python preset support for the contract.

## Implementation notes (worker)
Stale reports are deleted before the jobs; a failed `test` job records nothing.

## Integration notes (coordinator)

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (88d5a58): `check --full` passed, pushed, hosted CI passed. Worker claude sonnet
medium, first pass. The first `check --full` timed out after 900s with no failing test while three
workers ran their own checks (load about 13 on 4 CPUs); the rerun with one worker passed. The CDR
candidate is promoted as CDR-0030, accepted by the human on 2026-12-22. Follow-up RV-351 (PRE-051). Not usable
with a bundled preset until then. Not turned on for ravdo itself.
