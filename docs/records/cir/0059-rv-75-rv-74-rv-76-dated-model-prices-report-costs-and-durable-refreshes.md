---
id: doc-cir-59
title: 'CIR-0059: RV-75 RV-74 RV-76 Dated model prices, report costs and durable refreshes'
type: other
created_date: '2026-11-11'
---

# CIR-0059: RV-75 RV-74 RV-76 Dated model prices, report costs and durable refreshes

Status: done 2026-11-11 · Tasks: RV-75, RV-74, RV-76 · Decisions: CDR-0003 (proposed) · Commits: 8faae82, d3cc3b7, 90f3845, merge 9148981

**Scope / outcome.** A dated session model id now gets its base model's price. The report's cost per slice is covered by tests and shows 'unknown' when a model has no price. An applied price refresh survives `upgrade`.

**Changes** (significant only). `prices.rate_of`: an exact id wins; otherwise a trailing `-YYYYMMDD` or `-YYYY-MM-DD` is stripped. RV-74 needed no production change, because cost per slice already existed, so its commit adds CLI regression tests over all six report dimensions. RV-76: the local override `telemetry_prices.local.json` (CDR-0003) is left out of the lock and release copies and kept on upgrade, and a refresh that had edited the old seed is moved into it. telemetry-store.md documents the lookup order.

**Verification** Worker: RED/GREEN for RV-75 and RV-76, no RED possible for RV-74. The telemetry, install, upgrade and doctor suites pass under `test --full`, and `check --jobs 4` is green after each commit. Coordinator: `worker finish RV-75` ran `check --full`: All checks passed. Not verified: the live pricing pages, which only appear in fixtures.

**Deviations.** One Codex worker took all three tasks on one branch (codex/gpt-6.1-sol/medium, claim commit f20bfe5). The worker edited the three task files: it was launched before RV-125's rule, and the conflicts were resolved by hand in main's favour.

**Discoveries and limits.** RV-125's automatic resolution covers only the branch's own task file. A branch that carries several tasks still stops finish (RV-137). This was also the first live `worker finish` of a Codex worker: exit, harvest and close all worked.

**Follow-ups** (task ids). RV-137.
