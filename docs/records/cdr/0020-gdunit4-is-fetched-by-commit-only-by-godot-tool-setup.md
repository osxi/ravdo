---
id: decision-cdr-20
title: 'CDR-0020: GdUnit4 is fetched by commit only by godot-tool setup'
date: '2026-12-16'
status: accepted
---

# CDR-0020: GdUnit4 is fetched by commit only by godot-tool setup

Status: accepted

**Context.** RV-291: GdUnit4 is a project addon committed under `addons/gdUnit4/`, and a missing addon failed as a Godot script error.
**Decision.** `test` and `doctor` name a missing addon in one line before Godot runs. An opt-in `godot-tool setup` downloads GdUnit4 v6.2.3, pinned by its commit, into `addons/` and never overwrites an existing addon. `[commands] setup` stays unset, so `ravdo setup` never downloads.
**Consequences.** A moved tag cannot change the content. A version bump changes the hash and the comment. Users run `setup` by path. Alternatives not taken: the tag URL; a checksum of GitHub's generated archive; wiring into `ravdo setup`.
**Links.** RV-291, CIR-0204. Evidence: real download in a scratch project, run twice (second run unchanged).
**Acceptance.** Accepted as built by the human 2026-12-13 (interactive decision during batch 10).
