---
id: RV-383
title: '[CORE-102] telemetry prices updates one provider when the other''s page changed'
status: Done
assignee:
  - '@rv383'
created_date: '2026-12-24T03:15:20Z'
updated_date: '2026-12-24T04:28:02Z'
field_updated_at:
  status: '2026-12-24T04:28:02.743Z'
  assignee: '2026-12-24T03:27:08.964Z'
  content: '2026-12-24T04:28:02.744Z'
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
  - at: '2026-12-24T03:27:08Z'
    from: To Do
    status: In Progress
  - at: '2026-12-24T04:28:02Z'
    from: In Progress
    status: Done
    checked: {ac: [1, 2, 3], dod: [1, 2, 3, 4, 5]}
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
- [x] #1 When one page fails to parse, the other provider's prices can still be applied, and the failure is named and visible in the exit status
- [x] #2 The OpenAI layout with short and long context prices parses, tested with a synthetic fixture, and the docs say how a model with two prices is costed
- [x] #3 The shipped prices cover each model in this project's telemetry, with source and date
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
Batch 16 approved by the human 2026-12-23: provider claude, model sonnet, effort medium, wave 1.

Decided (human, 2026-12-23): a model with short and long context prices is costed at the short price, because telemetry does not split tokens by request size; the docs say that this can underestimate.

Public prices read by the coordinator on 2026-12-23 (USD per million tokens: input, output, cache read, cache write 5 min or 30 min, long cache write 1 h or 12 h). Claude page: claude-fable-5-2 8, 40, 0.2, 10, 16; claude-opus-5-6 4, 20, 0.2, 5, 8; claude-sonnet-5-6 2, 10, 0.1, 2.5, 4; claude-haiku-5-5 0.1, 0.5, 0.01, 0.125, 0.2. OpenAI page, first (standard) table, short / long: gpt-6.3-astra 8, 40, 0.4, 10, 20 / 16, 60, 0.8, 20, 40; gpt-6.2-sol 2, 10, 0.1, 2.5, 5 / 4, 15, 0.2, 5, 10; gpt-6.1-terra 1, 5, 0.05, 1.25, 2.5 / 2, 7.5, 0.1, 2.5, 5; gpt-6-luna 0.1, 0.5, 0.01, 0.125, 0.25 / 0.2, 0.75, 0.02, 0.25, 0.5. Cell layout: 'Short $8.00 Long $16.00'; other tables on the page still use plain cells.

Models in this project's telemetry: claude-sonnet-5-5, claude-sonnet-5-6, claude-opus-5-5, claude-opus-5-6, claude-haiku-5-5, gpt-6.1-sol. The pages no longer list claude-sonnet-5-5, claude-opus-5-5 or gpt-6.1-sol: keep their shipped entries and dates, and never drop a price because a page stopped listing the model.

Launched rv383: provider claude, model sonnet, effort medium.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
Shipped: telemetry prices reads each provider's page on its own, reads cells with short and long context prices, and ships prices for claude-opus-5-6 and claude-sonnet-5-6. Merge 20e6182. Checked: check --full green at the merge, Linux CI green; the coordinator ran the new parser on both live pages of 2026-12-23 and both parsed. Decision: CDR-0047. No CIR needed. Reachable: telemetry prices --apply; a machine with a local price file needs --apply to see the new prices.
<!-- SECTION:FINAL_SUMMARY:END -->
