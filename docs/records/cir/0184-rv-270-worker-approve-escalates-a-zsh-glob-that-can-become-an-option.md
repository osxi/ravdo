---
id: doc-cir-184
title: 'CIR-0184: RV-270: worker approve escalates a zsh glob that can become an option'
type: other
created_date: '2026-11-29'
---

# CIR-0184: RV-270: worker approve escalates a zsh glob that can become an option

Worker: claude sonnet high.

Status: done 2026-11-29 · Tasks: RV-270 · Decisions: CDR-0010, CDR-0012 · Commits: 8429825

**Scope / outcome.** `worker approve` escalates a zsh glob that can become an option or an outside
path; before, `sed -n p ^x`, `sed -n p a#-*` and `cat ../x~/../<worktree>/y*` were allowed.

**Changes** (significant only). `approvals.py`: zsh word marks, `zsh_path_risk()`. Tests,
`worker-approvals.md`, CHANGELOG.

**Verification** RED: 67 failing cases. Six related suites green under `test --full`; worker
`check --jobs 4`: `All checks passed. (184s)`. zsh 5.9: three seeded 4000-line differentials, only
allow to escalate, remaining violations only behind `$^`, `$=`, `$~`; exhaustive short words, 0.
Not verified: macOS, other zsh options or versions, a live prompt.

**Deviations.** Escalation only; looser than zsh; `HEAD^` and `HEAD~1` stay allowed.

**Discoveries and limits.** `~` exclusion can shorten a path that reads as inside. A dropped flag
before literal text remains allowed, and through it an allowed `sed -n p` line can run a command
in default zsh (`$=''-e'1e id'`). Glob redirect targets also remain allowed (follow-ups).

**Follow-ups** (task ids). RV-276 (PRC-115, raised to P0 with this slice's finding as criterion 2), RV-281 (PRC-120, P2).

## Implementation notes (worker)

Reachable: `.ravdo/ravdo worker approve` and `worker watch` use this policy by default; installed projects get it with a release and `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (160s); pushed. Hosted CI passed. CDR candidate dismissed: extends CDR-0012, as the approval note says, and escalates only. The dropped-flag hole stays open until RV-276: it is outside batch 8 and waits for the human.
