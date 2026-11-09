---
id: RV-28
title: '[CORE-008] Command dispatch seam: overrides, plugins and config --json'
status: Done
assignee:
  - '@worker'
created_date: '2026-10-30 03:47'
updated_date: '2026-11-09 03:57'
labels:
  - P0
  - size-L
  - lane-core
milestone: m-3
dependencies: []
priority: high
type: feature
ordinal: 28000
---

## Description

<!-- SECTION:DESCRIPTION:BEGIN -->
## Objective
Route every command through one dispatch table so any command can be an executable in any language (ADR-0005).

## Why (user value)
Parts of ravdo can be rewritten in another language, or written in the language that suits them, without touching the rest.

## Scope
Dispatch order: [commands.override] in ravdo.toml, built-in Python command, then ravdo-<cmd> in the project plugin directory (.ravdo-plugins/ by default, [plugins] dir in ravdo.toml overrides), then the bundled .ravdo/plugins/, then PATH. RAVDO_CONFIG is a temp file removed after the call. Plugin env: RAVDO_ROOT, RAVDO_PROTOCOL, RAVDO_CONFIG (resolved config JSON). New ravdo config --json as the only ravdo.toml parser plugins need. Move the cli.py if-chain into the table. protocol = 1 in the default config. Document the contract in framework/docs/process/ (plugins.md). doctor lists discovered plugins and overrides (if rv-5 is not yet done, doctor gains the line now).

## Out of scope
Board backends (CORE-009); any long-lived plugin server; Windows shebang support beyond a documented note.

## Verification
Tests with throwaway shell and Python plugins: override beats built-in, built-in beats PATH, missing plugin gives a clear error, env and exit code pass through, config --json round-trips ravdo.toml. A built-in command replaced by an override runs the override only.
<!-- SECTION:DESCRIPTION:END -->

## Acceptance Criteria
<!-- AC:BEGIN -->
- [x] #1 Commands dispatch through one table; the built-ins are unchanged from the user's view
- [x] #2 A plugin written in a non-Python language runs with RAVDO_ROOT, RAVDO_PROTOCOL and RAVDO_CONFIG set, and its exit code is ravdo's exit code
- [x] #3 [commands.override] replaces a built-in for that project only, and [plugins] dir moves the project plugin directory
- [x] #4 ravdo config --json prints the resolved config deterministically (sorted keys, no timestamps)
- [x] #5 The plugin contract is documented in the framework docs and covered by tests
<!-- AC:END -->

## Implementation Notes

<!-- SECTION:NOTES:BEGIN -->
Claimed 2026-10-30. Provider claude, model opus (strong tier), effort medium. Started after RV-32 merged (cli.py hotspot).

Worker: dispatch table in dispatch.py, lookup and protocol in plugins.py, doctor moved to doctor.py with the plugins/overrides line; config --json added; plugins.md documents the contract. Handoff in reports/rv-28-handoff.md (not committed; reports/ is ignored).
<!-- SECTION:NOTES:END -->
