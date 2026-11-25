---
id: doc-cir-100
title: 'CIR-0100: Node preset reads tool configs inside package.json'
type: other
created_date: '2026-11-25'
---

# CIR-0100: Node preset reads tool configs inside package.json

Status: done 2026-11-25 · Tasks: RV-161 · Decisions: none · Commits: 7e6f230, 2c76fcf

**Scope / outcome.** `node-tool` treats top-level `eslintConfig`, `prettier` and `jest` keys in package.json as configuring those tools, beside the config files. Scripts are now found by parsing `scripts` as JSON, so a nested `test` key (inside a jest config) no longer passes for a test script.

**Changes** (significant only). framework/presets/node/node-tool (`has_package_entry` via python3's json), framework/docs/process/presets.md, tests/test_node_preset.py.

**Verification** RED: three expected failures, plus the nested-key false match. GREEN on test_node_preset, test_presets and test_preset_profile under `--full`. Worker `check --full --jobs 4`: All checks passed (325s). After the coordinator's `worker refresh`, `worker finish`: `check --full` passed. Not verified: real eslint, prettier, jest, vitest, pnpm, yarn or bun (dry runs and a stub npm).

**Deviations.** JSON parsing uses python3, which ravdo already requires, instead of node; invalid package.json gives no entries and file detection still applies.

**Discoveries and limits.** None.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: codex gpt-6.1-sol effort medium (batch 2026-11-25, wave 5).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, `ravdo init --preset node` (or a detected Node stack), then `check`.
