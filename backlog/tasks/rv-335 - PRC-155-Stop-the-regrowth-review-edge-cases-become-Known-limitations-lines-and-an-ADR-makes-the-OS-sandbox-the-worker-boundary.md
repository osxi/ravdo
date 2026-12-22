---
id: RV-335
title: >-
  [PRC-155] Stop the regrowth: review edge cases become Known limitations lines,
  and an ADR makes the OS sandbox the worker boundary
status: Done
assignee:
  - '@rv335'
created_date: '2026-12-21 19:23'
updated_date: '2026-12-22 16:55'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-10
dependencies: []
priority: high
type: feature
ordinal: 332000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Twelve batches turned review edge cases into ~70 approve and ask-rule tasks. From now on an edge case becomes a "Known limitations" line in the owning doc; it becomes a task only for real user impact or the security boundary. An ADR records the decision that the OS sandbox is the boundary and that permission rules and `worker approve` are convenience.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 The managed AGENTS.md block, worker-contract.md, integration.md, the handoff template and the Definition of Done in config.yml say: an edge case is a Known limitations line; a task only for user impact or the security boundary
- [x] #2 `followups` refuses a bullet without `why: user|security`, with a test
- [x] #3 An accepted ADR: the OS sandbox is the worker boundary; permission rules and worker approve are convenience; it supersedes CDR-0010/11/12/15/16/21/22/24/25/27/28, and each superseded CDR carries a dated pointer to it
- [x] #4 No approve or ask-rule task is filed while this lands (the coordinator re-lists the board first)
<!-- AC:END -->

## Definition of Done
<!-- DOD:BEGIN -->
- [x] #1 check --full is green
- [x] #2 Privacy scan is clean
- [x] #3 Worker handoff read and CIR linked in Final Summary
- [x] #4 Docs updated if behavior changed
- [x] #5 Follow-ups filed as tasks
<!-- DOD:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Filed 2026-12-21 from the reviewed go-public plan (human decisions 2026-12-21: accept contributions, keep full history, OS sandbox is the worker boundary, Herdr optional with a headless fallback, long-tail tasks close as won't-fix with a documented limit, S1 lands shortly after the flip).

Batch 13 (approved 2026-12-21, AskUserQuestion): Claude workers only, max 3. W1, sonnet high. The coordinator shows the human the ADR (AskUserQuestion) before merge; if the human is away, it waits and the batch goes on. File no approve or ask-rule tasks.

Launched rv335: provider claude, model sonnet, effort high.

The human accepted ADR-0008 as written on 2026-12-22 (AskUserQuestion).
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0239 (docs/records/cir/0239-rv-335-review-edge-cases-become-known-limitations-lines-and-the-os-sandbox-is-the-worker-boundary.md). ADR-0008 accepted. No follow-ups.
<!-- SECTION:FINAL_SUMMARY:END -->
