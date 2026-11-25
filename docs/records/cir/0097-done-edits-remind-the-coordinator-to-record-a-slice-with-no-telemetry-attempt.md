---
id: doc-cir-97
title: 'CIR-0097: Done edits remind the coordinator to record a slice with no telemetry attempt'
type: other
created_date: '2026-11-25'
---

# CIR-0097: Done edits remind the coordinator to record a slice with no telemetry attempt

Status: done 2026-11-25 · Tasks: RV-146 · Decisions: none · Commits: 6207567, 4644223, ad8b454

**Scope / outcome.** Marking a task Done (`backlog task edit <ID> -s Done`, or the board's status update) with no telemetry attempt on record prints one stderr line with `.ravdo/ravdo telemetry coordinator <ID>`. The edit always succeeds; a broken telemetry store prints nothing.

**Changes** (significant only). framework/lib/ravdo/telemetry/prompt.py (new: `key`, `has_attempt`, `remind`), backlog_md.py (passthrough and `update_status`, lazy import), telemetry-store.md, automation-audit.md, CHANGELOG, tests/test_done_telemetry_prompt.py (8 tests).

**Verification** RED: two failures before the first version (RED for the revised quiet-on-coordinator behavior not captured separately). GREEN on 8 suites under `--full`. Worker `check --jobs 4`: All checks passed (210s). `worker finish`: `check --full` passed. Not verified live: the reminder line itself next to a real Done edit.

**Deviations.** "No worker attempt" read as "no telemetry attempt": integration.md records a coordinator slice (step 6) before marking Done (step 8), so a literal reading would fire on the documented path. The import is lazy to break a telemetry → board_backend → backlog_md cycle. Tests deep-copy `config.DEFAULTS`, which one test mutates.

**Discoveries and limits.** Attempts store task ids without zero padding; both sides are normalized.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

Worker: claude haiku effort medium (batch 2026-11-25, wave 4).

## Integration notes (coordinator)

CDR candidates: two implementation choices (advisory line in the board edit; any attempt silences it), kept in this CIR rather than as CDRs. Live: the real npx Backlog.md Done edit of RV-146, whose worker attempt was harvested, printed no reminder (the quiet path); the printing path was seen only in tests. Corrections: 0. Reachable: yes, any `.ravdo/ravdo backlog task edit RV-N -s Done`.
