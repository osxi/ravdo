---
id: decision-cdr-18
title: 'CDR-0018: Godot commands import the project before every run'
date: '2026-12-13'
status: accepted
---

# CDR-0018: Godot commands import the project before every run

Status: accepted

**Context.** RV-126: the wrapper imported a project only for `test`, and only when `.godot/` was missing. A `class_name` script added after the first import made `test` exit 105, and `smoke` printed the parse error and exited 0, because the class cache was stale.
**Decision.** `godot-tool` runs `godot --headless --path . --import` before `test`, `smoke`, `shot` and `run` every time, and writes `reports/.gdignore` so that the import leaves reports alone.
**Consequences.** Each command costs the import time, about 3 seconds on a small project and more on a large one. `.uid` and `.import` files appear as the editor would write them. Alternative not taken: import only when a script or asset is newer than the cache (faster, more shell).
**Links.** RV-126, CIR-0201. Evidence: exit 105 and the `smoke` parse error on Godot 4.7.2 before the change; both fixed after it.
**Acceptance.** Accepted as built by the human 2026-12-13 (interactive decision during batch 10).
