---
id: doc-cir-214
title: 'CIR-0214: RV-300: worker approve denies a >& target that hides a denied command substitution'
type: other
created_date: '2026-12-20'
---

# CIR-0214: RV-300: worker approve denies a >& target that hides a denied command substitution

**Slice:** RV-300. **What:** `judge()` denies a line whose `>&` target hides a command that a deny
rule matches, using `substitution_risk()`. **Why:** bash expands a `>&` target twice, so
`'$''(git push)'` slipped past the `$(` check in `split()` and only escalated; a human could then
answer `--once`. **Evidence:** RED then GREEN in `tests/test_approvals.py`; full suites above.
**Integration notes:** benign substitutions still escalate (RV-292); docs updated.

## Implementation notes (worker)

## Integration notes (coordinator)
