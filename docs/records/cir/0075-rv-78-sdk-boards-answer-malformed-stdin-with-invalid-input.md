---
id: doc-cir-75
title: 'CIR-0075: RV-78 SDK boards answer malformed stdin with invalid-input'
type: other
created_date: '2026-11-24'
---

# CIR-0075: RV-78 SDK boards answer malformed stdin with invalid-input

Status: done 2026-11-24 · Tasks: RV-78 · Decisions: none · Commits: d7b23f0

**Scope / outcome.** An SDK board given non-JSON (or non-object) stdin for `create` exits 1 with `{error, code: invalid-input}`. A new shared board conformance check, "malformed stdin is invalid-input", sends `not json`, `{` and `[1]` and confirms that each is refused and no file changes.

**Changes** (significant only). framework/lib/ravdo/board_sdk.py (`Failure.code`, `read_payload`), board_conformance.py (`raw_create`, new check), backlog_md.py, cli_bridge.py, tests/fixtures/ravdo-board-reference, framework/examples/board/shell-board, plugins.md, tests/test_board_sdk_input.py (new).

**Verification** Worker `check --jobs 4`: All checks passed (209s). Coordinator `worker finish` `check --full`: All checks passed (92s); the first finish on the RV-148 code. Not verified: the shell-board change was only syntax-checked with `sh -n`, because jq is absent here and its tests skip.

**Deviations.** The shared check must hold for every board, so backlog-md, cli-bridge, the reference fixture and the shell example also answer invalid-input. `[1]` (valid JSON, but not an object) counts as invalid-input.

**Discoveries and limits.** Third-party boards that return a different error now fail conformance; plugins.md states the rule.

**Follow-ups** (task ids). RV-153 (run the shell example with jq).

## Implementation notes (worker)

Worker: claude sonnet effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Reachable: yes, any create with malformed stdin, and every `board conformance` run.
