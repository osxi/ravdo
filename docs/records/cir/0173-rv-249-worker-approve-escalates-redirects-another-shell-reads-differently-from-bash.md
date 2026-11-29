---
id: doc-cir-173
title: 'CIR-0173: RV-249: worker approve escalates redirects another shell reads differently from bash'
type: other
created_date: '2026-11-28'
---

# CIR-0173: RV-249: worker approve escalates redirects another shell reads differently from bash

Worker: claude sonnet high.

Status: done 2026-11-28 · Tasks: RV-249 · Decisions: Extends CDR-0010 (candidate dismissed) · Commits: 3ab0844

**Scope / outcome.** `worker approve` escalates redirects that dash, zsh or busybox sh read
differently from bash; before, `ls &>o curl` or `grep -e {v} >o -e /etc/passwd` was allowed.

**Changes** (significant only). `approvals.py`: `other_shell_redirect()`. Tests,
`worker-approvals.md`, CHANGELOG.

**Verification** RED: 24 and 5 failures. GREEN: 18 modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (321s)`. Real zsh 5.9 confirms multi-digit numbers are words. Seeded
differential: no redirect difference it can observe (files and descriptors inside its sandbox;
a zsh target resolving outside is not seen). coordinator `check --full`: `All checks passed. (151s)`. Not verified: macOS, ksh, fish, a live prompt.

**Deviations.** Five forms beyond the criterion; escalation only, looser than the shells.

**Discoveries and limits.** zsh names a redirect from `{v} >out` despite the blank. Non-redirect
zsh expansions (`=cmd`, extendedglob `^`) remain allowed: default zsh turned `--output =ls` into
`--output /usr/bin/ls`, and with `extendedglob` `p ^x` expanded to `p` and a file named `-e1e id`.
RV-238 (deny rules and `{v}>o`) could also cover `git {v} >o push`, which escalates.

**Follow-ups** (task ids). RV-269 (PRC-111, P1), RV-270 (PRC-112, P2).

### Implementation notes (worker)

Reachable through `worker approve` and `worker watch`.

## Implementation notes (worker)

Reachable: `.ravdo/ravdo worker approve <agent>` and `worker watch` use this policy by default.
Installed projects get it with a release and `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (151s); hosted CI passed (run 46228951850); pushed. Ran last in the approvals lane (after RV-245 and RV-241) while zsh was missing; the human installed zsh 5.9 before launch. CDR candidate (escalate any redirect form a probed shell reads differently from bash) dismissed: it applies accepted CDR-0010's escalate-only principle to more shells; no line becomes newly allowed or denied.
