---
id: RV-7
title: '[PRC-001] Delegation and worker-contract docs, config-driven'
status: Done
assignee: []
created_date: '2026-10-30 03:11'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-M
  - lane-process
milestone: m-4
dependencies:
  - RV-1
priority: high
type: docs
ordinal: 7000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Write .ravdo/docs/process/delegation.md and worker-contract.md: when to delegate, model/effort tiers, ask-first list, approval table, contract text, Herdr workflow, Codex notes, and the fallback without Herdr.

## Why (user value)
Anyone (or any agent) coordinating work gets the same rules, and a person can change them in ravdo.toml instead of editing docs.

## Scope
Docs reference [models] and [policy] in ravdo.toml instead of naming models; contract text is a template with {prefix}, {check}, {handoff} placeholders (used by PRC-002). Provider rules: wait on a usage limit and resume the same model, never downgrade or switch providers silently, one Codex worker at a time (policy keys).

## Out of scope
The scripts (PRC-002); telemetry-driven suggestions (CORE-007).

## Verification
A doc test: every ravdo.toml key mentioned in the docs exists in config.DEFAULTS, and no doc names a specific model.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 delegation.md and worker-contract.md exist in framework/docs/process/ and describe the Herdr and no-Herdr paths
- [x] #2 Model tiers, ask-first list and provider rules come from ravdo.toml, not the prose
- [x] #3 A test keeps doc-mentioned config keys in sync with config.DEFAULTS
- [x] #4 No project-specific content from the source project appears
<!-- AC:END -->
