---
id: doc-cir-187
title: 'CIR-0187: RV-282: worker approve escalates a variable it does not trust'
type: other
created_date: '2026-11-29'
---

# CIR-0187: RV-282: worker approve escalates a variable it does not trust

Worker: claude sonnet high.

Status: done 2026-11-29 · Tasks: RV-282 · Decisions: CDR-0016 (accepted 2026-11-29) · Commits: a525d4b

**Scope / outcome.** `worker approve` escalates an environment prefix it does not trust; before, `VISUAL=./x git commit` and `XDG_CONFIG_HOME=cfg git diff` were allowed and ran a worktree program.

**Changes** (significant only). `approvals.py`: `SAFE_ENV`, `env_risk()`. Tests, `worker-approvals.md`, `delegation.md`, CHANGELOG.

**Verification** RED: 46, then 5 failures. Ten related suites OK under `test --full`; worker `check --jobs 4`: `All checks passed. (197s)`. git 2.47.3 probe; three seeded 4000-line differentials: only allow to escalate, and no unexpected program or variable on allowed lines in bash, dash and zsh with stubs. Not verified: live prompt, macOS, other versions.

**Deviations.** Trusted names, not a longer unsafe list; also quoted assignments and `env` globs; one RV-270 allow case removed.

**Discoveries and limits.** A quoted assignment (`'RAVDO_JOBS=./x' ls`) was allowed and ran a file. Configuration, hooks, exported variables and cache content are not judged. Names in the older unsafe list still escalate a line a deny rule matches.

**Follow-ups** (task ids). RV-286 (PRC-125, P2), RV-287 (PRC-126, P3).

## Implementation notes (worker)

Reachable: `.ravdo/ravdo worker approve` and `worker watch` use this policy by default; installed projects get it with a release and `upgrade`. It sees only lines that prompt (RV-283).

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (170s); pushed. Hosted CI passed. The human approved this slice as the 14th of batch 8 and accepted CDR-0016 as built.
