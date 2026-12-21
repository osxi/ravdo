---
id: RV-310
title: '[PRC-137] Codex worker rules cannot see a command hidden in a `>&` target'
status: Done
assignee:
  - '@rv310'
created_date: '2026-12-20 23:10'
updated_date: '2026-12-21 18:14'
labels:
  - P2
  - size-S
milestone: m-4
dependencies: []
priority: medium
type: spike
ordinal: 307000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Follow-up from RV-299.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 a decided and recorded answer (rule, sandbox note or accepted risk) for `git log >&'$''(git merge --help)'` running unprompted under the shipped Codex rules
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
Batch 12 (approved by the human 2026-12-21 via AskUserQuestion): settings lane W3, claude sonnet high. Human's answer: try a Codex rule that prompts on the quoted >& target; if no rule can see inside a redirect target, record it as an accepted risk in worker-approvals.md with the workspace-write sandbox as the remaining guard. No proposed CDR, no review-debt.

Launched rv310: provider claude, model sonnet, effort high.
<!-- SECTION:NOTES:END -->

## Final Summary

<!-- SECTION:FINAL_SUMMARY:BEGIN -->
CIR-0232 (docs/records/cir/0232-rv-310-a-command-inside-a-target-under-the-codex-rules-is-an-accepted-risk.md). Accepted risk recorded (human's batch 12 answer). Follow-up RV-330 (P2 spike: unsplit scripts bypass Codex forbidden rules).
<!-- SECTION:FINAL_SUMMARY:END -->
