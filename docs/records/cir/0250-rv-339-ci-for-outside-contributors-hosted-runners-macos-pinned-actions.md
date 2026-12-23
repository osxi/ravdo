---
id: doc-cir-250
title: 'CIR-0250: RV-339: CI for outside contributors: hosted runners, macOS, pinned actions'
type: other
created_date: '2026-12-23'
---

# CIR-0250: RV-339: CI for outside contributors: hosted runners, macOS, pinned actions

**Scope / outcome.** RV-339: CI is ready for outside contributors. Hosted runners only, every pull
request checked, macOS added, actions pinned by SHA with Dependabot, one `check` status to require.

**Changes.** `.github/workflows/ci.yml`, `.github/dependabot.yml`, `tests/test_ci_workflow.py`,
`CONTRIBUTING.md`, `checks.md`.

**Verification.** See the handoff; hosted and macOS runs still to be seen.

**Discoveries and limits.** A matrix job cannot itself be the required `check` context. Without
`/proc`, cancel and timeout miss a job's own-session children (`checks.md`).

**Follow-ups** (task ids). CORE-091 (macOS own-session children); RV-150 closes on the first
green macOS run.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (59b39d1): `check --full` `All checks passed. (213s)`, pushed. The first
hosted run of the new workflow passed (run 51205406257): Linux 3.11 and 3.14, macOS 3.14 (suite 154s)
and the `check` job. So the macOS criterion is met and RV-150 closes with this record. Worker claude
sonnet medium, first pass; the coordinator checked the three action SHAs upstream and resolved one
conflict in `checks.md`. CORE-091 is RV-354. The human steps before the flip are in the RV-342 record.
