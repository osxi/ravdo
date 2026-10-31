---
id: doc-cir-6
title: 'CIR-0006: RV-10: kickoff playbook and templates'
type: other
created_date: '2026-10-30'
---

# CIR-0006: RV-10: kickoff playbook and templates

Status: done 2026-10-31 · Tasks: RV-10 · Decisions: ADR-0001 · Commits: see the Merge RV-10 commit

**Scope / outcome.** Provider codex, model gpt-6.1-sol (standard tier), effort medium. kickoff.md covers a new project (interview, vision, charter, ADR-0001, milestones, seed tasks) and an existing one (read-only discovery, architecture notes, retroactive ADRs, a make-check-green task, issue import), ending when `ravdo ready` is clean. Reference templates for task, ADR, CDR, CIR and handoff sit under framework/templates.

**Changes** (significant only). New kickoff.md and five templates; links added from records.md and worker-contract.md. No executable code.

**Verification** Worker: no automated RED (prose only; gap shown by directory inspection), `check --jobs 4` All checks passed. Coordinator: `check --full --jobs 4` after the merge, All checks passed. Not verified: rendered Markdown; a real interview (RV-25 covers it).

**Deviations.** The ADR, CDR and CIR files document what `records new` already generates; the tool does not load them, so AC2 is reference parity, not a file-driven template system. The historical 26-task seed is kept and explained rather than forced into 10 to 20 tasks.

**Discoveries and limits.** Second Codex worker through `ravdo worker launch`: launch, watch, READY and a clean handoff worked with no manual steps.

**Follow-ups** (task ids). RV-2, RV-24, RV-25 and RV-52 already cover the open items.

## Implementation notes (worker)

See the handoff summary above.

## Integration notes (coordinator)

Merged with --no-ff, `check --full` green, telemetry harvested before the worktree was removed.
