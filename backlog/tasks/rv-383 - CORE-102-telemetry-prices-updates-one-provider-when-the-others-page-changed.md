---
id: RV-383
title: '[CORE-102] telemetry prices updates one provider when the other''s page changed'
status: To Do
assignee: []
created_date: '2026-12-24T03:15:20Z'
labels:
  - P2
  - size-S
  - lane-core
milestone: m-5
dependencies: []
priority: medium
type: bug
ordinal: 380000
workflow_history:
  - at: '2026-12-24T03:15:21Z'
    status: To Do
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
A changed price page of one provider does not block the other provider's prices.

## Why (user value)
Why: user. Run on 2026-12-23, `telemetry prices` stops with `openai: ... no longer parses (gpt-6.3-astra: cannot read the price 'Short $8.00 Long $16.00')` and `nothing was written`, so Claude prices cannot refresh either. The shipped file has no price for `claude-opus-5-6` or `claude-sonnet-5-6`, which more than 40 recorded attempts use. Confirmed on main at c2bddfe.

## Scope
The price reader for each provider, its failure report and exit status, and the shipped price file.

## Out of scope
Prices for models this project has not used.

## Verification
Failing test first; the relevant full suites; `check --full` at the merge. No test uses the network: price pages are synthetic fixtures.

## Decisions
RV-13, RV-76 and RV-166 built the reader. Write down how a model with two prices is costed.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 When one page fails to parse, the other provider's prices can still be applied, and the failure is named and visible in the exit status
- [ ] #2 The OpenAI layout with short and long context prices parses, tested with a synthetic fixture, and the docs say how a model with two prices is costed
- [ ] #3 The shipped prices cover each model in this project's telemetry, with source and date
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [ ] #1 check --full is green
- [ ] #2 Privacy scan is clean
- [ ] #3 Worker handoff read; Final Summary written (CIR linked if one was needed)
- [ ] #4 Docs updated if behavior changed
- [ ] #5 Follow-ups filed as tasks only for user impact or the security boundary; other edge cases are Known limitations lines
<!-- DOD:END -->
