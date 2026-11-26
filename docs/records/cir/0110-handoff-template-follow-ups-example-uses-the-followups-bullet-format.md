---
id: doc-cir-110
title: 'CIR-0110: Handoff template Follow-ups example uses the followups bullet format'
type: other
created_date: '2026-11-25'
---

# CIR-0110: Handoff template Follow-ups example uses the followups bullet format

---
id: doc-cir-<number>
title: 'CIR-<NNNN>: Handoff examples use the followups bullet format'
type: other
created_date: '2026-11-26'
---

CIR-<NNNN>: Handoff examples use the followups bullet format

Status: done 2026-11-26 · Tasks: RV-164 · Decisions: none · Commits: f86740f

**Scope / outcome.** The handoff template's `## Follow-ups` example is a real bullet that `ravdo followups` parses, not a backticked string. A test pins the template's example to the followups parser.

**Changes** (significant only). framework/templates/handoff.md (example bullet), tests/test_followups.py (template example test).

**Verification** RED: template example parsed to 0 items. GREEN: test_followups under `--full`. Fast `check --jobs 4`: All checks passed (255s).

**Deviations.** The test strips the ```` ```markdown ```` fence from the template before reading the section, because `handoff_section` ignores headings inside fences.

**Discoveries and limits.** A test fixture in tests/test_brief.py still uses free-text Follow-ups; filed as a follow-up.

**Follow-ups** (task ids). Filed by the coordinator from the handoff's Follow-ups section: the test_brief fixture item.

## Implementation notes (worker)

Worker: claude haiku (model claude-haiku-5-5), single slice, RV-164 only.

## Integration notes (coordinator)

None yet. Coordinator to decide on the test_brief follow-up and the PRC-065 id.

## Implementation notes (worker)

## Integration notes (coordinator)
