---
id: decision-cdr-42
title: 'CDR-0042: Godot test shards are off until a project asks'
date: '2026-12-23'
status: accepted
---

# CDR-0042: Godot test shards are off until a project asks

Status: accepted

**Context.** The Godot preset can split a test run over `RAVDO_JOBS` Godot processes. `check --jobs` already sets that variable, and upgrade replaces the preset's helper.
**Decision.** The run is split only with `godot-tool test --shards`, in new projects too.
**Consequences.** No project's tests start to share files or ports without its choice; whoever wants the speed edits one line. Alternatives not taken: on whenever `RAVDO_JOBS` is above 1, or on for new projects only. Tried with Godot 4.7.2 and GdUnit4 6.2.3: the same tests ran, and a failure, a crash and a parse error each failed the run.
**Links.** RV-363
**Acceptance.** Accepted by the human 2026-12-23 (interactive decision).
