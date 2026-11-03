---
id: doc-cir-30
title: 'CIR-0030: RV-66 pluggable notifier'
type: other
created_date: '2026-11-02'
---

# CIR-0030: RV-66 pluggable notifier

Status: done 2026-11-02 · Tasks: RV-66 · Decisions: ADR-0007 · Commits: merge of feat/rv-66-notifier-adapter

**Scope / outcome.** Worker watch events (BLOCKED, READY, dirty-handoff, idle, gone) also route to a selectable notifier (`[worker] notifier`, default stdout). No external destination is enabled by default; doctor reports the notifier.

**Changes** (significant only). notifier.py, notifier_stdout.py, notifier_conformance.py, ravdo-notifier-stdout plugin, worker.py emit(), docs worker-notifiers.md.

**Verification** check --full green (66s), clean merge. Not verified: real external sinks, Windows, notifier-specific hang test. Worker: claude sonnet high.

**Deviations.** Core still prints every event line; the notifier is an additional sink so a BYO selection cannot silence the watch. Payload omits worktree paths; summary capped at 300 chars. Delivery failure warns on stderr and the watch continues.

**Discoveries and limits.** Retry is left to the adapter.

**Follow-ups** (task ids). None.

## Implementation notes (worker)

## Integration notes (coordinator)
