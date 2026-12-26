---
id: RV-403
title: '[INS-045] Release v0.7.0'
status: To Do
assignee: []
created_date: '2026-12-25T00:23:11Z'
updated_date: '2026-12-26T20:42:50Z'
field_updated_at:
  content: '2026-12-26T20:42:50.999Z'
labels:
  - P1
  - size-S
  - lane-install
  - lane-human
milestone: m-3
dependencies:
  - RV-400
  - RV-408
  - RV-416
  - RV-417
priority: high
type: chore
ordinal: 400000
workflow_history:
  - at: '2026-12-25T00:23:11Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Why: user. New projects get the pinned framework (RV-400) only with a release. Until then README and docs/guide.md carry a note about v0.6.0.

About a week after v0.6.0 (2026-12-24), with what else is merged by then. The human gives the go, after using the pin in a real project. Steps: CONTRIBUTING.md, Releasing. macOS CI has not run on RV-400 yet.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 The human gave the go, and what the week with the pin turned up is fixed or filed
- [ ] #2 The note about v0.6.0 is gone from README and docs/guide.md
- [ ] #3 Hosted CI is green on Linux and macOS for the release commit
- [ ] #4 From the public tag, with an empty cache each: a default install, a second clone of it, an upgrade of a pinned and of a committed project
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
2026-12-26: the human kept the date at about 2026-12-31. The go is still theirs to give, after using the pin in a real project.

2026-12-26: the go is still the human's, about 2026-12-31. The RV-401 slices may land before it, with the setting off by default. macOS CI has passed with RV-400 included (run 51882105482, a593b60). ravdo-volleyball is still on 0.5.1 with the framework committed, so the pin has not been tried there.

2026-12-26, end of batch 19: RV-401 and its slices are Done and go into v0.7.0. Hosted CI passed on 9fe51c3 (run 51998429085, Linux and macOS). Before the release the human decides CDR-0058 (note verb) and CDR-0059, since both become public with it. Not tried yet: shared_main on two machines or with a hosted remote, and the pin in ravdo-volleyball.

2026-12-26: the human gave the GO for v0.7.0 as soon as RV-416 and RV-417 are merged, CI is green on Linux and macOS, and a trial of shared_main with two clones and a private GitHub repository passed. No wait for ravdo-volleyball. CDR-0058, CDR-0059 accepted, ADR-0012 confirmed.
<!-- SECTION:NOTES:END -->
