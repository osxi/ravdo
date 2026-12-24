---
id: RV-393
title: >-
  [PRE-061] Yarn 4: packages needed only by an optional package for another
  system fail the license check
status: In Progress
assignee:
  - '@rv393'
created_date: '2026-12-24T12:44:10Z'
updated_date: '2026-12-24T14:23:07Z'
field_updated_at:
  content: '2026-12-24T14:23:07.427Z'
  status: '2026-12-24T14:23:07.426Z'
  assignee: '2026-12-24T14:23:07.426Z'
labels:
  - P2
  - size-S
  - lane-presets
milestone: m-3
dependencies: []
priority: medium
ordinal: 390000
workflow_history:
  - at: '2026-12-24T12:44:10Z'
    status: To Do
  - at: '2026-12-24T14:23:07Z'
    from: To Do
    status: In Progress
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-375. A Vite project on Linux made with Yarn 4 still fails with 12 unknown licenses: fsevents (macOS only) needs node-gyp and its dependencies, which Yarn locks without a platform and does not install. pnpm and bun projects pass. Why: user. Needs a human decision first: passing these widens the rule of CDR-0051 that anything else unknown still fails. Yarn 1 cannot be solved from its lockfile.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 A Yarn 4 project whose only missing packages are needed solely by an optional package for another system passes, and each is printed as not judged
- [ ] #2 A missing package that anything installed needs still fails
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
Decided (human, 2026-12-24): list them as not judged. If nothing installed needs a missing package, and only a package excluded for this system does, it is printed as not judged and the check passes. A missing package that something installed needs still fails. CDR-0051 has the update.

Approved (human, 2026-12-24): claude opus medium, wave with RV-386 and RV-376, push after a green check --full, wait for the Linux CI jobs only.

Launched rv393: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->
