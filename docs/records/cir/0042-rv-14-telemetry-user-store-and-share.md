---
id: doc-cir-42
title: 'CIR-0042: RV-14 Telemetry user store and share'
type: other
created_date: '2026-11-08'
---

# CIR-0042: RV-14 Telemetry user store and share

Status: done 2026-11-08 · Tasks: RV-14 · Decisions: CDR-0001 (proposed) · Commits: merge of feat/rv-14-telemetry-share

**Scope / outcome.** `ravdo telemetry share [--yes]` copies this project's telemetry into a per-user store at ~/.local/share/ravdo/telemetry (RAVDO_TELEMETRY_HOME overrides it), tagged with project, kind and stack. It is idempotent. `[telemetry] share` = ask (default, prompts), auto (worker finish/close share after harvest) or never (refuses). Nothing leaves the machine.

**Changes** (significant only). telemetry/share.py (new), telemetry/__init__.py dispatch and usage, worker_finish.py auto-share step, cli.py help line, telemetry-store.md, integration.md, adapters.md, tests/test_telemetry_share.py, test_worker_finish.py.

**Verification** RED then GREEN; check --full green (47s) after merge. Not verified: a real finish/close with share = auto through Herdr (fake only). Worker: claude sonnet high; one correction round (merge main after RV-118, add the cli.py help line once RV-119 freed it), accepted after rework.

**Deviations.** Ids are `<project>:<id>` with `source_id`, and the project kind sits under `tags.kind`; promoted to CDR-0001. `--yes` added so ask works without a prompt. A failing auto-share stops close-out like other steps. XDG_DATA_HOME is not honored.

**Discoveries and limits.** The worker withheld HANDOFF COMPLETE while check failed on the RV-118 temp-path bug; the monitor then missed the completed handoff after the correction round (machine sleep likely).

**Follow-ups** (task ids). RV-15 reads the user store; it waits on CDR-0001.

## Implementation notes (worker)

## Integration notes (coordinator)

CDR candidate promoted to CDR-0001 (proposed): RV-15 depends on the shape and changing it needs a migration.
