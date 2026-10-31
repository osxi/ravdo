---
id: RV-63
title: '[CORE-030] Project command adapter conformance'
status: In Progress
assignee:
  - '@rv63'
created_date: '2026-10-31 02:43'
updated_date: '2026-10-31 04:52'
labels:
  - P1
  - size-M
  - lane-core
milestone: m-9
dependencies:
  - RV-59
ordinal: 63000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
RV-49 test/format-command gap: retain shell commands and command overrides from ADR-0005; specify their adapter profile and conformance under ADR-0007 after acceptance. Cover test_full fallback and RAVDO_JOBS; distinguish public overrides from check runner internal shell calls.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 Reusable conformance checks test and format execution, extra arguments, working directory, exit status, full fallback and job cap; shell defaults remain compatible and check/internal override semantics are documented and tested.
<!-- AC:END -->
