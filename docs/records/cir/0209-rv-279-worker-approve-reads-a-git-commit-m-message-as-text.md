---
id: doc-cir-209
title: 'CIR-0209: RV-279: worker approve reads a git commit -m message as text'
type: other
created_date: '2026-12-19'
---

# CIR-0209: RV-279: worker approve reads a git commit -m message as text

Worker: claude sonnet high.

Status: done 2026-12-19 · Tasks: RV-279 · Decisions: CDR-0022 · Commits: 0ae0874

**Scope / outcome.** `git commit -madd/remove` and `-am/x` are allowed; before, the attached-path rule escalated them. `git commit -F/etc/x` still escalates.

**Changes** (significant only). `approvals.py`: `COMMIT_MESSAGE`. Tests in `test_approvals.py`; `worker-approvals.md`; CHANGELOG.

**Verification** RED: 40 failures. GREEN: approvals and worker suites under `test --full`. git 2.47.3 sweep: no allowed line opened the outside file. Differential: 116 changes, all escalate to allow. Worker `check --jobs 4`: `All checks passed.`; coordinator `check --full` green at merge. Not verified: zsh, a live prompt, other git versions, macOS.

**Deviations.** Only `-m` values are exempt (CDR-0022, accepted by the human).

**Discoveries and limits.** A message that starts with a slash, such as `-m "/api returns 404"`, is still read as a path (RV-305).

**Follow-ups** (task ids). RV-305.

## Implementation notes (worker)

Reachable: `worker approve` and `worker watch` use this policy by default; installed projects get it on `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed.
