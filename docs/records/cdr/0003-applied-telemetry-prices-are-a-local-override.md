---
id: decision-cdr-3
title: 'CDR-0003: Applied telemetry prices are a local override'
date: '2026-11-11'
status: accepted
---

# CDR-0003: Applied telemetry prices are a local override

Status: accepted

**Context.** `telemetry_prices.json` is managed data under `.ravdo/data/`. `telemetry prices --apply` rewrote it in place, so the next `upgrade` either refused (an edited managed file) or, with `--force`, threw the refresh away (RV-76).

**Decision.** An applied refresh is written to `.ravdo/data/telemetry_prices.local.json`. Price lookups read it before the shipped seed. The lock leaves it out of the managed hashes, install never copies it, and upgrade keeps it (with `--force` too). On upgrade, an older refresh that edited the seed is moved into the override, and the seed is updated.

**Consequences.** The override is gitignored by the existing `*.local.*` rule, so applied prices are local to the machine, like the telemetry store. While the override exists it shadows newer seed prices; deleting it brings the seed back. No config key or migration file. Alternatives considered: move prices outside `.ravdo` and pass project config to every reader; or keep the edited seed on upgrade, which would block seed updates.

**Links.** RV-76, CIR-0059, framework/lib/ravdo/telemetry/prices.py, framework/lib/ravdo/lock.py, tests/test_upgrade.py.

**Acceptance.** Proposed by the coordinator 2026-11-11 at RV-76 integration. Accepted by the human 2026-11-24 (coordinator prompt, after the v0.2.0 release that ships it). Follow-ups: none.
