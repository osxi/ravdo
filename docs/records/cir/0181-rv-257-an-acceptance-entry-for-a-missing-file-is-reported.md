---
id: doc-cir-181
title: 'CIR-0181: RV-257: an acceptance entry for a missing file is reported'
type: other
created_date: '2026-11-29'
---

# CIR-0181: RV-257: an acceptance entry for a missing file is reported

Worker: claude sonnet medium.

Status: done 2026-11-29 · Tasks: RV-257 · Decisions: CDR-0014 (accepted 2026-11-29) · Commits: 0b0dd66

**Scope / outcome.** `check` fails in a new `acceptance record` step on a `.ravdo-changelog.json` path that accepts a version but is no file in the project, whatever the changelog settings are.

**Changes** (significant only). `changelog_check.record_step()`; `check.quick_steps()`; tests; `checks.md`, README, CONTRIBUTING, CHANGELOG.

**Verification** RED: 19 failures, 3 errors. GREEN: 3 related modules under `test --full`; worker `check --jobs 4`: `All checks passed. (360s)`. Not verified: `check --full`, a downstream upgrade, non-Linux.

**Deviations.** Separate step; outside and directory paths fail; empty tables pass; unusable record fails with the guard off.

**Discoveries and limits.** By reading `tagged()`, a moved changelog is not compared with tags that hold it under the old name.

**Follow-ups** (task ids). RV-277 (PRC-116, P3).

## Implementation notes (worker)

Reachable: `.ravdo/ravdo check` adds the step once `.ravdo-changelog.json` exists, in a project made by `ravdo init` or upgraded to a release with this change. This repository has no record file, so its own check does not show the step.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (181s); pushed. Hosted CI passed. CDR-0014 proposed and review-debt set: the human should judge whether the step may ignore the RV-223 opt-out.
