---
id: doc-cir-217
title: 'CIR-0217: RV-295: the Godot preset''s smoke fails on script errors'
type: other
created_date: '2026-12-20'
---

# CIR-0217: RV-295: the Godot preset's smoke fails on script errors

**RV-295: Godot `smoke` fails on script errors.** Worker claude sonnet medium. Scope: Godot exits 0
after a script error (CIR-0201), so `godot-tool smoke` scans the output for `SCRIPT ERROR:` and
exits 1; Godot's own nonzero exit passes through. Verification: real Godot 4.7.2 exit 1 on a parse
error and 0 on a valid script; 22 preset tests OK; worker check passed. Not verified: other Godot
versions. Reachable: yes, through `ravdo smoke` in any Godot project that has this preset.

## Reachable from a fresh start?
Yes. `ravdo init` picks the Godot preset, and `ravdo smoke` runs the wrapper. Existing projects get
it with `ravdo upgrade`.

## Implementation notes (worker)

## Integration notes (coordinator)
