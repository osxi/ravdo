---
id: doc-cir-85
title: 'CIR-0085: Node/TypeScript preset'
type: other
created_date: '2026-11-24'
---

# CIR-0085: Node/TypeScript preset

Status: done 2026-11-24 · Tasks: RV-20 · Decisions: CDR-0002 · Commits: 561d219, 43c6c15

**Scope / outcome.** A `node` preset. Its commands go through `.ravdo/presets/node/node-tool`, which runs package.json's `test`/`lint`/`format` scripts. Without a script it falls back to vitest or jest, eslint or prettier when their config file exists, and otherwise skips with a note and exits 0. The package manager comes from the lockfile (pnpm, yarn, bun, else npm).

**Changes** (significant only). framework/presets/node.toml, framework/presets/node/node-tool, tests/fixtures/presets/node/, tests/test_node_preset.py, tests/test_presets.py.

**Verification** Tests written first, in dry-run mode. `worker finish`: `check --full` All checks passed (99s). Coordinator, with real Node 22 and npm: a scratch install with a `node --test` script passed `check` (1 test ran), a failing test made `test` exit 1, and an unconfigured lint skipped. Not verified: pnpm, yarn, bun, eslint, vitest, jest or prettier.

**Deviations.** The preset is named `node`, matching the detected stack. Script detection is a grep, not a JSON parse. There are no run/shot commands. An existing test's unmatched stack changed from node to rails.

**Discoveries and limits.** With no test script and no runner config, `test` skips and exits 0, so a Node project with no tests can pass `check`. The worker had no Node on PATH; this machine's Node is reachable only through asdf shims. Inline package.json configs aren't read (RV-161).

**Follow-ups** (task ids). RV-161.

## Implementation notes (worker)

Worker: claude sonnet effort medium (wave 2026-11-24).

## Integration notes (coordinator)

CDR candidates: none. Corrections: 0. Reachable: yes, via `ravdo init --preset node`; init also picks it for a detected Node stack.
