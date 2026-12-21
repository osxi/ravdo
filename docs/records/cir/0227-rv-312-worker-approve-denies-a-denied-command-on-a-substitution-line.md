---
id: doc-cir-227
title: 'CIR-0227: RV-312: worker approve denies a denied command on a substitution line'
type: other
created_date: '2026-12-21'
---

# CIR-0227: RV-312: worker approve denies a denied command on a substitution line

**CIR-NNNN: RV-312: worker approve denies a denied command on a substitution line**

Status: done 2026-12-21 · Tasks: RV-312 · Decisions: none · Commits: 397a937, dea6818

**Scope / outcome.** A line with `$(` or a backtick that holds a denied command, in a substitution
or beside it, is denied instead of escalated.

**Changes** (significant only). Quote-aware substitution scan in `approvals.py`; docs and changelog.

**Verification** RED captured three times in `tests/test_approvals.py`, then GREEN. Full:
`test_approvals`, `test_approvals_ugrep`, `test_doctor_checks`, `test_worker` OK
(`test_approvals`: `1 modules (full, 4 jobs) in 32.8s: OK`). Fast check:
`All checks passed. (347s)`. Reachable from `worker approve` and `worker watch`. Not verified: real
bash, live panes.

**Deviations.** Heredoc commands and prompt descriptions are not read.

**Discoveries and limits.** `split()` refuses a whole line for one `$(`, so no deny rule saw it.

**Follow-ups** (task ids). RV-324 (PRC-147), RV-325 (PRC-148), RV-326 (PRC-149), RV-327 (PRC-150).

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (57b7f94): `check --full` `All checks passed. (324s)`, hosted CI passed. Worker claude sonnet high; one coordinator intervention: a shell-heredoc test edit carrying `$(git push)` text was denied, and the worker switched to the editor tool. The differential run was dropped with it (RV-327). Worker's decision candidate (deny only what bash runs; heredocs and prompt prose not read) is recorded here, not as a CDR: it moves lines only from escalate to deny, and anything it misses still escalates. Visible change: a read-only command that a deny rule matches (e.g. `$(git remote get-url origin)`) is now denied inside a substitution, as it is on its own. Not verified: real bash, live panes.
