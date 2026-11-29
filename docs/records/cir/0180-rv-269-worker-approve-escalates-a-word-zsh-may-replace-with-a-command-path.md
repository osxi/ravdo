---
id: doc-cir-180
title: 'CIR-0180: RV-269: worker approve escalates a word zsh may replace with a command path'
type: other
created_date: '2026-11-29'
---

# CIR-0180: RV-269: worker approve escalates a word zsh may replace with a command path

Worker: claude sonnet high.

Status: done 2026-11-29 · Tasks: RV-269 · Decisions: CDR-0010 · Commits: 35c5a07

**Scope / outcome.** `worker approve` escalates words in which zsh may replace `=name` with a
command's path; before, `git diff --output =ls` was allowed.

**Changes** (significant only). `approvals.py`: `zsh_equals()`. Tests, `worker-approvals.md`,
CHANGELOG.

**Verification** RED: 33 and 11 failures. Four suites green under `test --full`; worker
`check --jobs 4`: `All checks passed. (338s)`. zsh 5.9: seeded 4000-line runs (seeds 1, 3, 2)
with 0 equals differences among allowed lines; exhaustive `$`-prefix probe, 0 allowed
expansions. Not verified: macOS, other options or versions, a live prompt.

**Deviations.** Covers `magicequalsubst`; looser than zsh; escalation only.

**Discoveries and limits.** Empty quotes and `$^`, `$=`, `$~` naming nothing leave `=` first.
`cat $=HOME/x` and relatives remain allowed (RV-276).

**Follow-ups** (task ids). RV-276 (PRC-115, P1).

## Implementation notes (worker)

Reachable: `.ravdo/ravdo worker approve` and `worker watch` use this policy by default; installed projects get it with a release and `upgrade`.

## Integration notes (coordinator)

Merged with `worker finish`; `check --full` green (347s); pushed. Hosted CI passed. CDR candidate dismissed: covered by CDR-0010 (escalate only), as for RV-249. A 20000-line run before the last fix found `ls >$^''=''zz""`, which the worker then fixed. RV-276 is an open allow: zsh expands `$=HOME` to the home folder.
