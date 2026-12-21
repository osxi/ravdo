---
id: RV-324
title: '[PRC-147] Worker approve reads a command with a heredoc for denied commands'
status: To Do
assignee: []
created_date: '2026-12-21 17:09'
labels:
  - P3
  - size-M
milestone: m-4
dependencies: []
priority: low
type: feature
ordinal: 321000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-312.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `cat <<EOF` with a body line `$(git push)` gets verdict deny and a quoted-delimiter body naming it does not
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read and CIR linked in Final Summary
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks
<!-- DOD:END -->
