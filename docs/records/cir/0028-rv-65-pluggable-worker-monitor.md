---
id: doc-cir-28
title: 'CIR-0028: RV-65 pluggable worker monitor'
type: other
created_date: '2026-11-02'
---

# CIR-0028: RV-65 pluggable worker monitor

Status: done 2026-11-02 · Tasks: RV-65 · Decisions: ADR-0007 · Commits: merge of feat/rv-65-monitor-adapter

**Scope / outcome.** Worker status probing sits behind a selectable monitor (`[worker] monitor`, default herdr) with five normalized statuses; core keeps handoff marker, commit count, clean worktree, idle and gone policy. Synthetic git/tmux monitors pass shared conformance; doctor reports the monitor.

**Changes** (significant only). monitor.py, monitor_herdr.py, monitor_conformance.py, ravdo-monitor-herdr plugin, worker.py watch uses the seam, docs worker-monitors.md.

**Verification** check --full green (58s) after merge. Not verified: real Herdr/tmux sessions, Windows. Worker: codex gpt-6.1-sol high.

**Deviations.** Optional hint field keeps the Herdr approval message; git probe failures now fail visibly. Coordinator resolved conflicts in cli.py, doctor.py, test_dispatch.py (RV-68 overlap). Worker stalled on a network-install prompt (ruff); declined and redirected to the repo .venv.

**Discoveries and limits.** Workers lacking ruff on PATH keep asking to download it (see RV-104).

**Follow-ups** (task ids). RV-66.

## Implementation notes (worker)

## Integration notes (coordinator)
