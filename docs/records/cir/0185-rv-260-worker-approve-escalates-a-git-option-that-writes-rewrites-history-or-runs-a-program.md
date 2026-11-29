---
id: doc-cir-185
title: 'CIR-0185: RV-260: worker approve escalates a git option that writes, rewrites history or runs a program'
type: other
created_date: '2026-11-29'
---

# CIR-0185: RV-260: worker approve escalates a git option that writes, rewrites history or runs a program

Worker: claude sonnet high.

Status: done 2026-11-29 · Tasks: RV-260 · Decisions: CDR-0015 (accepted 2026-11-29) · Commits: a0d7c2a, dab9240

**Scope / outcome.** `worker approve` escalates a typed git option that writes a file, rewrites
history or runs a program; before, `git add -f x`, `git commit --amend -m x` and
`git diff --output=x` were allowed.

**Changes** (significant only). `approvals.py`: `git_risk()` and its tables. Tests,
`worker-approvals.md`, CHANGELOG.

**Verification** RED: 76 failures, then 1 and 11. `test --full` OK; worker `check --jobs 4`:
`All checks passed. (202s)`. git 2.47.3 sweep and seeded 4000-line differentials: only allow to
escalate; run in git, allowed lines showed no effect beyond the plain command. Not verified: live
prompt, other git versions, macOS, zsh.

**Deviations.** A risky-option list, not an allowlist; escalation only; looser than git;
`--no-verify` and `log -p|-S|-G` stay allowed.

**Discoveries and limits.** Configuration and hooks still run programs on allowed lines.
`VISUAL=` and `XDG_CONFIG_HOME=` prefixes are allowed and run programs. Shipped worker settings
allow these git commands, so they may never prompt. `$=''--amend` is open until RV-276.

**Follow-ups** (task ids). RV-282 (PRC-121, P1), RV-283 (PRC-122, P1), RV-284 (PRC-123, P3), RV-285 (PRC-124, P3); `$=''--amend` added to RV-276.

## Implementation notes (worker)

Reachable: `.ravdo/ravdo worker approve` and `worker watch` use this policy by default; installed projects get it with a release and `upgrade`. It sees only lines that prompt: the shipped Claude settings allow these git commands (RV-283).

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (171s); pushed. Hosted CI passed. The human accepted CDR-0015 as built, raised RV-283 from P2 to P1 for the next batch, and approved RV-282 as a 14th slice after RV-276.
