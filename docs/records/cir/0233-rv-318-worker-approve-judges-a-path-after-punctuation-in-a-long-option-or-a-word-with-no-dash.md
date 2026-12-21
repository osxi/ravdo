---
id: doc-cir-233
title: 'CIR-0233: RV-318: worker approve judges a path after punctuation in a long option or a word with no dash'
type: other
created_date: '2026-12-21'
---

# CIR-0233: RV-318: worker approve judges a path after punctuation in a long option or a word with no dash

Worker: claude sonnet high.

Status: done 2026-12-21 · Tasks: RV-318 · Decisions: CDR-0010, CDR-0012, CDR-0022, CDR-0025 ·
Commits: 82fee01

**Scope / outcome.** `worker approve` escalates `--p=a,/etc/x` and `@/etc/x` under any allow rule;
before, they were allowed.

**Changes** (significant only). `approvals.py`: `held_path_risk()`. Tests, `worker-approvals.md`,
CHANGELOG.

**Verification** RED: 19 failures. Related suites green under `test --full`; worker
`check --jobs 4`: `All checks passed. (337s)`. Seeded 4000-line differential: 127 changes allow to
escalate, none newly allowed or softened. Not verified: zsh, macOS, a live prompt.

**Deviations.** Reported last; `cat`, `head`, `ls`, `pwd`, `tail`, `sed` exempt; a space and a
folder-ending `/` do not start a value; `@~1` is a commit count.

**Discoveries and limits.** URLs, `git show :/fix` and `c++/x` now escalate. A path after a space in
a quoted long option is not judged.

**Follow-ups** (task ids). A path after a space in a quoted long option (PRC-153 (RV-331)).

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (97c611b): `check --full` `All checks passed. (445s)`, hosted CI passed. Worker claude sonnet high, first pass. The worker's decision candidate (punctuation in long options and dashless words may start a path; `cat`, `head`, `ls`, `pwd`, `tail`, `sed` exempt) is recorded here, not as a CDR: it only moves lines from allow to escalate (127 of 4000 in the differential; nothing newly allowed). Harmless lines that now escalate: `git add :/`, `git show :/fix`, URLs, a quoted title with `(/api)` passed to `.ravdo/ravdo`. Not verified: zsh, macOS, a live prompt, a real-program sweep.
