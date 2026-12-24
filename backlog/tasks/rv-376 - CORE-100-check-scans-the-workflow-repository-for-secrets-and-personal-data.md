---
id: RV-376
title: '[CORE-100] check scans the workflow repository for secrets and personal data'
status: Done
assignee:
  - '@rv376'
created_date: '2026-12-24T02:32:31Z'
updated_date: '2026-12-24T15:09:21Z'
field_updated_at:
  status: '2026-12-24T15:09:21.054Z'
  assignee: '2026-12-24T14:23:39.072Z'
  content: '2026-12-24T15:09:21.054Z'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-11
dependencies:
  - RV-373
priority: medium
type: feature
ordinal: 373000
workflow_history:
  - at: '2026-12-24T02:32:31Z'
    status: To Do
  - at: '2026-12-24T14:23:39Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T15:09:21Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2], dod: [1, 2, 3, 4, 5]}
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
With a separate workflow repository (ADR-0009) the privacy scan and the spelling check read only the code checkout, so a key or personal data committed to the workflow repository is not reported. Found by RV-373; a Known limitation in plugins.md until then. The workflow repository is private, which lowers the risk but does not remove it: internal moves its files into the code repository.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 In a linked project a synthetic key in a committed workflow file fails ravdo check, and the message names the file and the workflow folder
- [x] #2 Without a link the privacy scan reads the same files as before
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
Approved (human, 2026-12-24): claude opus medium. Scope is the privacy scan only; the spelling check stays a Known limitation.

Launched rv376: provider claude, model opus, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
With a separate workflow repository, scan and check also read that repository's files with the same [privacy] settings; a finding names the workflow folder and the file, never the text. A workflow folder that is not the root of its own git repository fails the scan. Without a link nothing changes. Checked by the coordinator in a real linked project: a synthetic key that passed before now fails scan and check. check --full green at the merge. The spelling check still reads only the code checkout (plugins.md, Known limitations). Follow-up: CORE-108. No CIR. Users get it with the next release.
<!-- SECTION:FINAL_SUMMARY:END -->
