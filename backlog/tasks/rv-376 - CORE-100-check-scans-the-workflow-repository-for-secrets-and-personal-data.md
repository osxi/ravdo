---
id: RV-376
title: '[CORE-100] check scans the workflow repository for secrets and personal data'
status: To Do
assignee: []
created_date: '2026-12-24T02:32:31Z'
updated_date: '2026-12-24T14:22:34Z'
field_updated_at:
  content: '2026-12-24T14:22:34.293Z'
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
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
With a separate workflow repository (ADR-0009) the privacy scan and the spelling check read only the code checkout, so a key or personal data committed to the workflow repository is not reported. Found by RV-373; a Known limitation in plugins.md until then. The workflow repository is private, which lowers the risk but does not remove it: internal moves its files into the code repository.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 In a linked project a synthetic key in a committed workflow file fails ravdo check, and the message names the file and the workflow folder
- [ ] #2 Without a link the privacy scan reads the same files as before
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
Approved (human, 2026-12-24): claude opus medium. Scope is the privacy scan only; the spelling check stays a Known limitation.
<!-- SECTION:NOTES:END -->
