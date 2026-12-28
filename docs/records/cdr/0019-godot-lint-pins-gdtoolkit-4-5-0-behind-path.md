---
id: decision-cdr-19
title: 'CDR-0019: Godot lint pins gdtoolkit 4.5.0 behind PATH'
date: '2026-12-16'
status: accepted
---

# CDR-0019: Godot lint pins gdtoolkit 4.5.0 behind PATH

Status: accepted

**Context.** RV-291: the Godot preset ran gdlint and gdformat only from PATH, and a missing gdtoolkit failed as a raw xargs error. Godot 4 needs gdtoolkit 4.x.
**Decision.** `godot-tool lint` and `format` use gdlint/gdformat from PATH; otherwise `uvx` with the exact spec `gdtoolkit==4.5.0`, overridable with `GDTOOLKIT_SPEC`; otherwise one line naming the install command.
**Consequences.** Reproducible: 4.5.0 is the version CIR-0201 ran. The pin is bumped by hand. A gdtoolkit on PATH wins whatever its version, even 3.x (RV-301). Alternative not taken: an open `4.*` spec (drifts).
**Links.** RV-291, CIR-0204, CIR-0201. Evidence: tests and an offline real run through `uvx`.
**Acceptance.** Accepted as built by the human 2026-12-13 (interactive decision during batch 10).
**Update 2026-12-25 (RV-301; behavior chosen by the coordinator within the task's criterion, confirmed by the human 2026-12-26).** A gdlint or gdformat on PATH that reports 3.x no longer wins: the pinned spec runs through `uvx`, and without `uvx` one line names the version found. A 4.x, or a version that cannot be read, still wins.
**Update 2026-12-28 (RV-422).** The pin moved by hand to `gdtoolkit==4.8.0`, checked with a real run of both versions through `uvx`. The rest of the decision stands.
