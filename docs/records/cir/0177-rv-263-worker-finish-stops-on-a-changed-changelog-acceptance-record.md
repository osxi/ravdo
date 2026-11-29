---
id: doc-cir-177
title: 'CIR-0177: RV-263: worker finish stops on a changed changelog acceptance record'
type: other
created_date: '2026-11-29'
---

# CIR-0177: RV-263: worker finish stops on a changed changelog acceptance record

Worker: claude sonnet medium.

Status: done 2026-11-29 · Tasks: RV-263 · Decisions: None · Commits: 1e809de

**Scope / outcome.** `worker finish` stops before merging a branch that changes
`.ravdo-changelog.json` since its merge base, until the coordinator passes `--changelog-reviewed`
for that run. This covers direct edits of the record, which the command prompts (CIR-0169,
CIR-0175) do not.

**Changes** (significant only). `worker_finish.py`: gate and flag. Tests, `delegation.md`,
`integration.md`, `checks.md`, `worker-approvals.md`, CHANGELOG. No ravdo.toml key changed.

**Verification.** RED: 3 failures of 64. GREEN: 8 modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (338s)`. Not verified: live Herdr run, non-Linux.

**Deviations.** `finish` only; `close` rejects the flag.

**Discoveries and limits.** A branch already merged into HEAD, including a merge by hand, is not
flagged. The flag records no proof that the diff was read.

**Follow-ups** (task ids). RV-272 (PRC-113, P3).

## Implementation notes (worker)

Reachable: `.ravdo/ravdo worker finish <ID>` uses the gate by default; installed projects get it with a release and `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (213s); pushed. Hosted CI passed. The flag and the stop are the human's decision (batch 8 approval), so no CDR. No real finish of a branch that changes the record has run yet.
