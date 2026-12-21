---
id: doc-cir-219
title: 'CIR-0219: RV-296: the Godot preset ignores its generated cache'
type: other
created_date: '2026-12-20'
---

# CIR-0219: RV-296: the Godot preset ignores its generated cache

Title: RV-296: the Godot preset ignores its generated cache

Status: worker slice complete; coordinator integration pending. Task: RV-296. Decisions: none.

Scope/outcome: A Godot project starting without `.gitignore` gains `/.godot/` in ravdo's managed block. Cache files generated during check no longer appear in Git status. Shared block refresh retains the rule on upgrade and preserves project-owned rules outside the block.

Changes: managed block generation, two Godot preset tests, preset documentation, changelog.

Verification: RED captured with two cache files in Git status; full Godot suite then passed. Final gates recorded above.

Discoveries/limits: Selection uses the recorded `godot` preset header. Existing tracked cache files are unaffected by ignore rules. Real Godot was unnecessary for testing Git ignore behavior.

Follow-ups: none. Integration notes: coordinator assigns CIR number and records full merge-gate results.

## Implementation notes (worker)

## Integration notes (coordinator)
