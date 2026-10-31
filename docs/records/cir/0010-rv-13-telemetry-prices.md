---
id: doc-cir-10
title: 'CIR-0010: RV-13: telemetry prices'
type: other
created_date: '2026-10-30'
---

# CIR-0010: RV-13: telemetry prices

Status: done 2026-10-30 · Tasks: RV-13 · Decisions: none · Commits: see the Merge RV-13 commit

**Scope / outcome.** Provider claude, model sonnet (standard tier), effort medium. `ravdo telemetry prices [--apply]` fetches the public Claude and OpenAI pricing pages and proposes changes; `--apply` writes them. The seeded framework/data/telemetry_prices.json holds 8 models with sources and effective dates.

**Changes** (significant only). New telemetry/prices.py (parsers, merge, atomic write); `prices` subcommand; fixtures for both pages.

**Verification** Worker: RED on missing module; check All checks passed (245 tests); live run seeded the file. Coordinator: `check --full --jobs 4` after the merge, All checks passed. Not verified: a real layout change; proxies.

**Deviations.** Pages carry no date, so the fetch date is `effective`. Haiku's long-prompt tier is skipped. Models missing from a page are kept and flagged.

**Discoveries and limits.** Managed data means upgrade overwrites a local refresh. Nothing reads the prices yet.

**Follow-ups** (task ids). RV-74, RV-75, RV-76.

## Implementation notes (worker)

See the handoff summary.

## Integration notes (coordinator)

Merged with --no-ff, no conflicts; check --full green. Prices sources checked: only the two public pricing pages.
