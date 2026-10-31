---
id: doc-cir-12
title: 'CIR-0012: RV-59: shared adapter transport and conformance harness'
type: other
created_date: '2026-10-30'
---

# CIR-0012: RV-59: shared adapter transport and conformance harness

Status: done 2026-10-30 · Tasks: RV-59 · Decisions: ADR-0005, ADR-0006, ADR-0007 · Commits: see the Merge RV-59 commit

**Scope / outcome.** Provider claude, model opus (strong tier), effort high. ADR-0007's shared adapter transport and reusable conformance checks are implemented; the board runs on them with its wire format and suite kept. RV-60 to RV-68 build on `adapter.resolve` and `adapter_conformance.first`/`last`.

**Changes** (significant only). New adapter.py (locate, resolve, call with timeout and process-group kill, validated capabilities, no fallback) and adapter_conformance.py; board_backend builds on Adapter; the board suite wraps its checks with the shared ones (17 checks); a synthetic misbehaving fixture adapter; adapters.md and plugins.md updated.

**Verification** Worker: check All checks passed (249 tests). Coordinator: `check --full --jobs 4` after the merge, All checks passed; `board conformance` 17 of 17 for the default and flat-files backends. Not verified: Windows; a grandchild that starts its own session survives the group kill; real vendor CLIs through cli-bridge.

**Deviations.** Board negotiates capabilities lazily so `ready` stays one process (a wrong-protocol board is caught at install, init, passthrough and conformance, not on reads). Install and init now refuse an incomplete board. The 120 s timeout is a module constant. Error codes pass through unvalidated.

**Discoveries and limits.** The lazy negotiation and timeout choices are CDR candidates in the worker handoff; no CDR written yet.

**Follow-ups** (task ids). RV-78, RV-79.

## Implementation notes (worker)

See the handoff summary.

## Integration notes (coordinator)

Merged last with --no-ff after RV-42, RV-3, RV-13 and RV-45; no conflicts; check --full green.
