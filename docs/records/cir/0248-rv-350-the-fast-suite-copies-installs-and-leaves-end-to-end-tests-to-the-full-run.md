---
id: doc-cir-248
title: 'CIR-0248: RV-350: the fast suite copies installs and leaves end-to-end tests to the full run'
type: other
created_date: '2026-12-22'
---

# CIR-0248: RV-350: the fast suite copies installs and leaves end-to-end tests to the full run

**Summary.** The fast suite copies installed projects, runs preset commands directly and leaves
end-to-end tests to `test --full`. Wall time on an idle 4-core machine fell from 148s to 98s (87s in
a second run); the 60s target was not met.

**Module time, fast suite** (idle machine, back to back, 4 jobs):

| Module | Before | After |
| --- | --- | --- |
| test_preset_setup | 71.4s | 23.9s |
| test_install | 52.8s | 8.4s |
| test_godot_preset | 38.7s | 11.8s |
| test_monitor | 29.9s | 11.2s |
| test_preset_locked_commands | 27.5s | 5.6s |
| test_notifier | 25.8s | 11.4s |
| test_gitattributes | 23.6s | 3.0s |
| test_sqlite_board | 17.7s | 13.5s |
| test_upgrade | 17.5s | 2.5s |
| whole suite (module time) | 590s | 384s |
| whole suite (wall) | 148.3s | 98.0s |

**What changed.** One `init` per preset and fixture per module, then copies. Install, upgrade, real
uv and cargo, and fixture-adapter tests are full-only, with stub and unit tests added. This also
completes RV-337 criterion #3 for tests about install and upgrade.

**Coverage.** No test removed; 70 moved to full-only; all pass under `test --full`.

**Risks.** The fast check no longer runs upgrades, init rollback, real uv and cargo, or
broken-adapter detection.

**Open.** 60s needs cuts in other modules (287s of module time) or a new target.

## Implementation notes (worker)

## Integration notes (coordinator)

Merged by `worker finish` (8ce8760): `check --full` passed, pushed, hosted CI passed. Worker claude sonnet
high, first pass. The coordinator compared test names on both sides: none removed, six added. The 60s
criterion is not met. On 2026-12-22 the human set the v0.3.0 limits to 120s fast and 300s full, which
RV-338 enforces, and moved 60s to RV-352 (EN-015), after the public flip. This also completes RV-337
criterion #3. The trade-off: a worker's fast check no longer runs upgrades through the CLI, init
rollback, real uv and cargo, or broken-adapter detection; the full check before every merge and hosted
CI do.
