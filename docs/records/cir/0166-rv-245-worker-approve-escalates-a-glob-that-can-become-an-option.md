---
id: doc-cir-166
title: 'CIR-0166: RV-245: worker approve escalates a glob that can become an option'
type: other
created_date: '2026-11-28'
---

# CIR-0166: RV-245: worker approve escalates a glob that can become an option

Worker: claude sonnet (Sonnet 5.5), high.

Status: done 2026-11-28 · Tasks: RV-245 · Decisions: CDR-0012 (accepted 2026-11-28) · Commits: 441f343

**Scope / outcome.** `worker approve` escalates a glob that can become an option of an allowed
command; before, `sed -n p *` could run a command and `git diff */x` could write outside the
worktree.

**Changes** (significant only). `approvals.py`: `glob_risk()`, `INTO_PATH`, exempt set. Tests,
`worker-approvals.md`, CHANGELOG.

**Verification** Live probes reproduced the attacks. RED: 39 failures. GREEN: 27 modules under
`test --full`; worker `check --jobs 4`: `All checks passed. (288s)`. Seeded differential: only
allow to escalate. Not verified: BSD, busybox, zsh.

**Deviations.** Covers all non-exempt commands; `--` is not modeled.

**Discoveries and limits.** `*/x` is only one form: a literal `--file=*/x` also climbs out. Typed
options that read or write files remain allowed (follow-ups).

**Follow-ups** (task ids). RV-258 (PRC-105, P2), RV-259 (PRC-106), RV-260 (PRC-107).

## Implementation notes (worker)

Reachable: `.ravdo/ravdo worker approve <agent>` and `worker watch` use this policy by default.

## Integration notes (coordinator)

Merged with `worker finish`, `check --full` green (153s); the agent exit hung on a Claude Code feedback-drafts dialog, closed with Esc (draft left for the human), then `worker close`; pushed. CDR candidate promoted to CDR-0012 (proposed): narrows every configured allow rule for globs, which the human should judge; RV-245 labeled review-debt. Worker error, verified harmless: it ran `git config` (deny-listed) in throwaway scratch repositories, then sent two more such commands, both declined; this repository's identity is unchanged. Follow-up ids renumbered (PRC-103/104 taken by RV-256/257).
