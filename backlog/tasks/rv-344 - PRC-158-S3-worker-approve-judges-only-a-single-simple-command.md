---
id: RV-344
title: '[PRC-158] S3: worker approve judges only a single simple command'
status: Done
assignee:
  - '@rv344'
created_date: '2026-12-21T19:23:00Z'
updated_date: '2026-12-24T01:24:21Z'
field_updated_at:
  status: '2026-12-24T01:24:21.377Z'
  assignee: '2026-12-24T00:56:16.668Z'
  labels: '2026-12-23T23:31:21.753Z'
  content: '2026-12-24T01:24:21.377Z'
labels:
  - P2
  - size-M
  - lane-process
milestone: m-11
dependencies:
  - RV-343
  - RV-370
  - RV-345
priority: medium
type: feature
ordinal: 341000
workflow_history:
  - at: '2026-12-24T00:56:16Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T01:24:21Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
With S1 enforced, worker approve stops trying to be a parser-level boundary. S2 (short shipped settings) was split into RV-370 on 2026-12-23.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 S3: worker approve escalates anything but a single simple command (about 900 lines out of approvals.py)
- [x] #2 The criteria of the tasks closed as superseded in RV-336 are must-escalate tests
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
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

Human decisions 2026-12-23 (batch 15): split into RV-370 (settings, first) and this task (approvals.py, after it). ADR-0008 already supersedes the approvals CDRs, so no new record is needed. A noted criterion that asks for a deny is met by an escalate, unless a plain deny rule still matches the simple command.

Launched rv344: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: worker approve judges one simple command and escalates every other line; approvals.py went from 1487 to 654 lines. The superseded criteria are tests (SupersededTaskTest); RV-117, 297, 311 and 327 are not about a verdict and have none. Merge c4da911. Checked: check --full green; the worker compared old and new code on about 280,000 random lines with no line newly allowed; the coordinator tried about 55 risky lines (none allowed) and nine everyday ones (all allowed). Hosted CI: both Linux jobs passed, macOS not waited for. Not verified: a live Claude or Codex prompt. No CIR: ADR-0008 and worker-approvals.md hold it. Reachable: worker approve and the BLOCKED line of worker watch.
<!-- SECTION:FINAL_SUMMARY:END -->
