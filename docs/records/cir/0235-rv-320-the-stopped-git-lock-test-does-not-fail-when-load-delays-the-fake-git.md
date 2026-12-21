---
id: doc-cir-235
title: 'CIR-0235: RV-320: the stopped-git lock test does not fail when load delays the fake git'
type: other
created_date: '2026-12-21'
---

# CIR-0235: RV-320: the stopped-git lock test does not fail when load delays the fake git

**Title:** RV-320: isolate stopped-git cleanup from the production deadline

**Scope / outcome.** The stopped-git integration fixture tolerates a trap delayed beyond the production grace period without changing the production five-second SIGKILL policy.

**Changes.** `tests/test_install.py`: test-only grace period, delayed-trap regression, direct deadline/escalation tests, and sleeper setup before the signal.

**Verification.** RED reproduced a leftover lock with a forced 5.1-second trap delay. GREEN: full install suite passed (one module, 136.2 seconds). Final `check --jobs 4`: `All checks passed. (314s)`; privacy scan clean.

**Deviations.** The cleanup assertion uses a test-only deadline; separate tests cover production timing policy.

**Discoveries and limits.** Shell traps run external commands and can exceed the production deadline under load. The test retains a finite 30-second grace period.

**Follow-ups.** None.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (e81d694): `check --full` `All checks passed. (341s)`, hosted CI passed. Worker codex gpt-6.1-sol medium, first pass; the Codex update prompt was skipped with Esc and the launch resumed. Test-only: production keeps its five-second grace; the fixture gets 30 seconds, and direct tests keep the production deadline and SIGKILL covered. Not verified: scheduler stalls past 30 seconds.
