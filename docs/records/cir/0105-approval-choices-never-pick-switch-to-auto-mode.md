---
id: doc-cir-105
title: 'CIR-0105: Approval choices never pick switch to auto mode'
type: other
created_date: '2026-11-25'
---

# CIR-0105: Approval choices never pick switch to auto mode

Status: done 2026-11-25 · Tasks: RV-168 · Decisions: none · Commits: c710069

**Scope / outcome.** `worker approve` never answers with a mode-switching yes option.
**Changes.** approvals.py (`AUTO`, `choice`, `parse`, `assess`, escalation flags), tests, worker-approvals.md, CHANGELOG.
**Verification** RED then GREEN; final check passed (147s). Not verified: a live pane.
**Deviations.** An auto-only prompt still parses and escalates.
**Discoveries and limits.** A label wrapped before "switch to" is not recognized; a plain Yes listed first is unaffected. Reachable: yes.
**Follow-ups.** None specific.

## Implementation notes (worker)

## Integration notes (coordinator)
