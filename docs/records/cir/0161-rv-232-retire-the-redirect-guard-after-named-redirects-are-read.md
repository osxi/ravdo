---
id: doc-cir-161
title: 'CIR-0161: RV-232: retire the redirect guard after named redirects are read'
type: other
created_date: '2026-11-28'
---

# CIR-0161: RV-232: retire the redirect guard after named redirects are read

Worker: claude sonnet high (provider, model, effort).

Status: done 2026-11-28 · Tasks: RV-232 · Decisions: rests on CDR-0010 (proposed) · Commits: 1233b8c

**Scope / outcome.** `grep "/etc/[x]" notes.txt > out.txt` is allowed: a quoted grep glob is
trusted beside any redirect, because the one redirect bash reads differently, `{v}>out`, already
escalates (RV-230).

**Changes** (significant only). `approvals.py`: removed the redirect clause of `live_globs()` and
`PLAIN_REDIRECT`; tests (the `{v}` quoted-glob lines now escalate, not deny); `worker-approvals.md`;
CHANGELOG.

**Verification** RED: 14 failures. GREEN: 11 related modules under `test --full`; worker
`check --jobs 4`: `All checks passed. (158s)`; coordinator `check --full`: `All checks passed.
(143s)`. Differential, seed 232, 37,157 distinct lines: 2,076 deny to allow, 584 deny to escalate,
no other change. Each newly allowed line ran in a synthetic worktree watched with inotify: bash
5.2.37 and `bash --posix` opened no outside file; dash 60 lines, busybox sh 1 (multi-digit
descriptors, `&>>`). A control with `named_redirect` disabled found 5 in bash.

**Deviations.** Retired in full, not kept beside `&>` and multi-digit descriptors: the dash and
busybox lines already open outside files with a plain path under the old policy.

**Discoveries and limits.** Under dash, `ls &>o curl` runs `curl`, which skips the deny rules; the
policy assumes bash (RV-249, P1). If CDR-0010 is rejected or superseded, the new model must also
cover `live_globs()` or the guard returns.

**Follow-ups** (task ids). PRC-096 (RV-249).

## Implementation notes (worker)

Reachable through normal `worker approve`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green; pushed. PRC-096 raised to P1 (deny bypass under
dash, like RV-244).
