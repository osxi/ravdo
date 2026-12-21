---
id: doc-cir-230
title: 'CIR-0230: RV-315, RV-316: worker approve reads --message text and more valueless commit options'
type: other
created_date: '2026-12-21'
---

# CIR-0230: RV-315, RV-316: worker approve reads --message text and more valueless commit options

Status: done 2026-12-21 · Tasks: RV-315, RV-316 · Decisions: CDR-0022, CDR-0025 (extension
proposed) · Commits: d9d5468

**Scope / outcome.** `git commit --message "/api returns 404"`, `--message=/api` and a message after
`--allow-empty-message`, `--no-status` and other valueless long options are allowed. `--file /etc/x`
and `--author -m /etc/x` still deny.

**Changes.** `approvals.py`: `commit_messages()`, `COMMIT_FLAGS`. Tests, `worker-approvals.md`,
CHANGELOG.

**Verification.** RED captured. Approvals and worker suites pass under `test --full`; worker
`check --jobs 4`: `All checks passed. (440s)`. Differential: 1266 of 16000 verdicts changed, none
stricter. git 2.47.3 strace sweep: none of 189 newly allowed lines opened an outside path. Not
verified: zsh, a live prompt, other git versions, macOS.

**Deviations.** Ten flags beyond the two named; exact `--message` only.

**Discoveries and limits.** Abbreviated names and `--no-<valued>` forms stay judged. Reachable
through `worker approve`.

**Follow-ups.** None.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (dfc6efe): `check --full` `All checks passed. (341s)`, hosted CI passed. Worker claude sonnet high, first pass; RV-315 and RV-316 on one branch. The human accepted the extension of CDR-0025 before merge; recorded as a dated update line on CDR-0025. Not verified: zsh, a live approval prompt, other git versions, macOS.
