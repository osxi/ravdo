---
id: doc-cir-63
title: 'CIR-0063: Coordinator slices recorded in telemetry'
type: other
created_date: '2026-11-12'
---

# CIR-0063: Coordinator slices recorded in telemetry

Status: done 2026-11-12 · Tasks: RV-123 · Decisions: none · Commits: 063604a, merge 5201efd

**Scope / outcome.** A slice the coordinator implements on main now gets a telemetry attempt tied to its task id with one command, `telemetry coordinator <ID> [--seconds N]`. `telemetry suggest` excludes those attempts, because no worker model was chosen for them; telemetry-store.md says so.

**Changes** (significant only). `harvest.coordinator_attempt` and `coordinator_run`: attempt id `coordinator:<ID>`, provider and source `coordinator`, category, size and lane from the board, no tokens, optional `duration_s`. It also writes `accepted = true` (source coordinator) unless an `accepted` outcome exists. `suggest.slices` skips source `coordinator`. Docs: telemetry-store.md, integration.md step 6, delegation.md, the automation-audit row.

**Verification** Worker: RED captured (`coordinator` returned 2, test_telemetry failed); `check --jobs 4` green. Coordinator: `worker finish RV-123` ran `check --full`: All checks passed (57s). Not verified: a run against a real coordinator session.

**Deviations.** An attempt record rather than outcome-only, so `report` shows a `coordinator` provider row at zero cost. The extra `accepted` outcome was not in the task. The audit row is intentionally manual: nothing triggers the command. Provider/model/effort: claude/sonnet/high.

**Discoveries and limits.** `worker finish` removed the worktree and with it the handoff in its ignored `reports/`, so this CIR was written from the handoff digest and the diff (RV-145). The `accepted = true` value meets RV-82's new first_pass|after_rework|rejected values (noted on RV-82).

**Follow-ups** (task ids). RV-145, RV-146.
