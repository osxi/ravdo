---
id: RV-382
title: '[INS-038] The first check in an existing project gets past an author email'
status: Done
assignee:
  - '@rv382'
created_date: '2026-12-24T03:15:20Z'
updated_date: '2026-12-24T05:41:21Z'
field_updated_at:
  status: '2026-12-24T05:41:21.498Z'
  assignee: '2026-12-24T04:56:13.721Z'
  content: '2026-12-24T05:41:21.498Z'
labels:
  - P1
  - size-S
  - lane-install
milestone: m-3
dependencies:
  - RV-378
priority: high
type: feature
ordinal: 379000
workflow_history:
  - at: '2026-12-24T03:15:20Z'
    status: To Do
  - at: '2026-12-24T04:56:13Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T05:41:21Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3, 4], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A person who installs ravdo into an existing project learns how to allow a known address, and still sees the results of the other jobs.

## Why (user value)
Why: user. An ordinary `author` field with an email in `package.json` fails the first `check`, and no lint or test runs. The message offers `privacy-ok`, but JSON has no comments. `[privacy] allow_emails` solves it and appears in no guide or process doc; only CDR-0008 mentions it. Reproduced on main at c2bddfe on 2026-12-23 with a synthetic project.

## Scope
The message and the docs name the setting. A scan finding still fails the check, but the other jobs run and report first.

Reproduce: commit a `package.json` whose author has an address outside the reserved example domains, run `init . --yes`, then `check`.

## Out of scope
Weakening the scan, allowing manifest authors by default, or a findings baseline.

## Verification
Failing test first; the relevant full suites; `check --full` at the merge.

## Decisions
RV-338 and CDR-0033 make `check` stop early on cheap failures. Running the jobs after a scan finding is an exception: say so there in a dated update line.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 An email finding names the file, the line and the setting with a placeholder, such as allow_emails = ["<address or @domain>"], and never prints the address, because CI logs are public
- [x] #2 With a scan finding check still runs format, lint and tests, shows their results and exits nonzero
- [x] #3 A secret finding never suggests allow_emails
- [x] #4 The guide's install or troubleshooting section covers it
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Batch 16 approved by the human 2026-12-23: provider claude, model sonnet, effort medium, wave 3.

Launched rv382: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: an email finding names [privacy] allow_emails with a placeholder and never prints the address; a privacy finding no longer stops check at once, so format, lint and tests run and report before it fails; ravdo scan honors allow_emails too; the guide covers it. Merge 93a2b04. Checked: check --full green at the merge, Linux CI green; the coordinator ran it in a synthetic Node project: the finding failed the check after the jobs ran, and the check passed once the domain was allowed. CDR-0033 has the dated update. No CIR needed. Reachable: a new install; an existing project after ravdo upgrade.
<!-- SECTION:FINAL_SUMMARY:END -->
