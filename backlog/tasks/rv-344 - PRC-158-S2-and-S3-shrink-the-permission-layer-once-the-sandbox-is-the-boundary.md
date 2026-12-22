---
id: RV-344
title: >-
  [PRC-158] S2 and S3: shrink the permission layer once the sandbox is the
  boundary
status: To Do
assignee: []
created_date: '2026-12-21 19:23'
updated_date: '2026-12-22 17:05'
labels:
  - P2
  - size-L
  - lane-process
milestone: m-11
dependencies:
  - RV-343
priority: medium
type: feature
ordinal: 341000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
With S1 enforced, shipped settings and worker approve stop trying to be a parser-level boundary.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 S2: shipped settings are short; the 198 ask patterns are gone
- [ ] #2 S3: worker approve escalates anything but a single simple command (about 900 lines out of approvals.py)
- [ ] #3 The criteria of the tasks closed as superseded in RV-336 are must-escalate tests
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

Criteria of the tasks closed as superseded in RV-336. Turn them into must-escalate tests where they still apply; the ones that ask for an allow (RV-254, RV-255, RV-287) or that are not about a verdict (RV-117, RV-297, RV-311, RV-327) are input to the S2/S3 design, not tests as written:
- RV-117: A deny entry can carry its own message
- RV-238: `git {v}>o push` is denied
- RV-254: `sed -n 's/a/b/p' notes.txt` is allowed while `s/a/b/w o` and `s/a/b/e` still escalate
- RV-255: `sed -n '/def/p' notes.txt` is allowed instead of denied, while `sed -n 'w /tmp/x' notes.txt` still escalates
- RV-259: `wc --files0-from=list.txt` and `wc --files0-from=*` escalate
- RV-287: with `LC_ALL` configured as trusted `LC_ALL=C grep x notes.txt` is allowed, and without it the line escalates
- RV-297: `worker approve` on an update dialog reports it as an update prompt and sends no key
- RV-311: the same `>&` probe is held in an interactive session
- RV-324: `cat <<EOF` with a body line `$(git push)` gets verdict deny and a quoted-delimiter body naming it does not
- RV-325: `cat <(git push)` gets verdict deny
- RV-326: `git push ${REMOTE}`, `git push &` and `(git push)` get verdict deny
- RV-327: a capped run (4000 lines, with a timeout) with a stub `git` finds no line denied for a substitution that bash does not run
- RV-328: `git add -nvAf x` and `git status -sbzv` prompt in a live worker while `git add -nv x` and `git status -sb` do not
- RV-331: `python3 scripts/x.py '--cmd=rm /etc/x'` escalates under `allow = ["python3 scripts/*"]`
- RV-334: with default rules `git status !"'"'; rm x \'` and `git status #!"'"'; rm x \'` are not allowed
<!-- SECTION:NOTES:END -->
