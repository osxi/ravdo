---
id: RV-13
title: '[CORE-005] Telemetry prices: reseed and refresh'
status: Done
assignee:
  - '@claude'
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:57'
labels:
  - P2
  - size-M
  - lane-core
milestone: m-5
dependencies:
  - RV-12
priority: medium
type: feature
ordinal: 13000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Ship telemetry_prices.json as managed data (reseeded from the public pricing pages) and the `telemetry prices [--apply]` refresh tool.

## Why (user value)
Cost per slice in the report is only as good as the prices behind it.

## Scope
Fetch the public Claude and OpenAI pricing pages, propose changes with sources and effective dates, apply only on --apply. Source notes carry no references to the source project. This is the one place a network call is made (explicit command).

## Out of scope
Automatic refresh.

## Verification
Parser tests on saved page fixtures; proposal/apply tests.

## Risks / open questions
Pricing pages change layout: fail loudly, never write a guess.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 `ravdo telemetry prices` prints a proposal and `--apply` writes it
- [ ] #2 A page that no longer parses fails with a clear message and writes nothing
- [ ] #3 The seeded prices file has current sources and no source-project references
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Worker: claude sonnet, default effort (wave 2026-10-30)
<!-- SECTION:NOTES:END -->
