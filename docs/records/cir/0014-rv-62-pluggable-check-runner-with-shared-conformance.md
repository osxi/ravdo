---
id: doc-cir-14
title: 'CIR-0014: RV-62: pluggable check runner with shared conformance'
type: other
created_date: '2026-10-31'
---

# CIR-0014: RV-62: pluggable check runner with shared conformance

Status: done 2026-10-31 · Tasks: RV-62 · Decisions: ADR-0005, ADR-0007 · Commits: see the Merge RV-62 commit (af12346)

Provider and model: claude sonnet default.

**Scope / outcome.** Provider claude, model sonnet. The check runner is an ADR-0007 profile: the host owns quick gates, job selection and logs; a runner (`shell` bundled, or `ravdo-check-<name>`/path) executes jobs with cap, timeout and cleanup. RV-63 builds on it.
**Changes.** check_runner.py, check_conformance.py, ravdo-check-shell, host in check.py, doctor line, synthetic BYO fixture, docs.
**Verification.** Worker: All checks passed (112s); conformance 10 of 10 for the bundled in-process, bundled executable and synthetic runner. Not verified: Windows, detached-session kill.
**Deviations.** See the handoff. **Follow-ups.** RV-63 plus the two suggestions.

## Integration notes (coordinator)

Full check passed (97s) after the merge; privacy scan clean. Decision for RV-63 left open by this slice (runner jobs and dispatch) was taken there.
