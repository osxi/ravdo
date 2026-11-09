---
id: RV-53
title: '[PRC-016] worker launch detects a model the agent rejects'
status: Done
assignee:
  - '@rv53'
created_date: '2026-10-31 01:17'
updated_date: '2026-11-09 03:58'
labels:
  - P2
  - size-S
  - lane-process
milestone: m-4
dependencies: []
priority: medium
type: feature
ordinal: 53000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
Found launching RV-34: when Codex rejects the model ("The 'sol' model is not supported when using Codex with a ChatGPT account") launch still printed success. After the contract is sent, read the pane briefly and fail with the agent's message when it reports an unsupported model or a usage error.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [ ] #1 worker launch exits non-zero and prints the agent's message when the pane shows an unsupported-model error, covered by a fake-herdr test
<!-- AC:END -->
