---
id: doc-cir-183
title: 'CIR-0183: RV-258: worker approve escalates a path attached to a short option'
type: other
created_date: '2026-11-29'
---

# CIR-0183: RV-258: worker approve escalates a path attached to a short option

Worker: claude sonnet high.

Status: done 2026-11-29 · Tasks: RV-258 · Decisions: CDR-0010, CDR-0012 · Commits: 16ce71e, 4a55c29

**Scope / outcome.** `worker approve` escalates a path attached to a short option that can be outside the worktree, clusters included; before, `grep -f/etc/passwd` and `git commit -F../x` were allowed.

**Changes** (significant only). `approvals.py`: `attached_risk()`. Tests, `worker-approvals.md`, CHANGELOG.

**Verification** RED: 45 failures. Related suites green under `test --full`; worker `check --jobs 4`: `All checks passed. (187s)`. Seeded 4000-line differential: only allow to escalate; under `strace`, no newly allowed line opened the outside file. Not verified: zsh, busybox, BSD, ugrep, a live prompt.

**Deviations.** Value-taking options are not modeled; `sed -e` scripts and `grep -e` patterns are exempt; escalation only.

**Discoveries and limits.** Some harmless lines (`git commit -madd/remove`) now escalate. Paths after other punctuation are not judged.

**Follow-ups** (task ids). RV-278 (PRC-117, P3), RV-279 (PRC-118, P3), RV-280 (PRC-119, P2).

## Implementation notes (worker)

Reachable: `.ravdo/ravdo worker approve` and `worker watch` use this policy by default; installed projects get it with a release and `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (167s); pushed. Hosted CI passed. CDR candidate dismissed: escalate-only under any allow rule follows CDR-0010 and CDR-0012 and the batch 8 approval. The coordinator raised RV-280 from P3 to P2: the policy's grep reading was only checked against GNU grep, and Claude Code's shell can run ugrep as grep.
