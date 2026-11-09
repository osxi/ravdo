---
id: RV-46
title: '[CORE-018] CLI-bridge board backend and a backend SDK'
status: Done
assignee:
  - '@rv46'
created_date: '2026-10-31 00:46'
updated_date: '2026-11-09 03:58'
labels:
  - P1
  - size-L
  - lane-core
milestone: m-9
dependencies:
  - RV-29
priority: high
type: feature
ordinal: 46000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Let users wire any tool as the board without writing a full plugin, and make writing one easy.

## Scope
Bundled `cli-bridge` backend: [board.cli] maps each ADR-0006 verb to a command template with JSON in and out (jq-friendly), so a shell script or vendor CLI can serve as the board. A small Python SDK module (base class, JSON helpers, conformance harness entry point) and a shell example. A guide: 'Bring your own board'.

## Verification
A sample backend written only in shell passes the conformance suite.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 cli-bridge maps all verbs to configured commands and reports clear errors
- [x] #2 SDK exposes a base class and a one-line way to run the conformance suite against a backend
- [x] #3 Docs contain a worked example in shell and one in Python
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Implemented: cli_bridge.py + plugins/ravdo-board-cli-bridge, board_sdk.py, examples/board/{shell-board,python-board}, docs/process/bring-your-own-board.md. Conformance passes for both examples.
<!-- SECTION:NOTES:END -->
