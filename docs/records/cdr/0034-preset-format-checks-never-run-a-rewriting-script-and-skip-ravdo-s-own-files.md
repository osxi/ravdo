---
id: decision-cdr-34
title: 'CDR-0034: Preset format checks never run a rewriting script and skip ravdo''s own files'
date: '2026-12-23'
status: accepted
---

# CDR-0034: Preset format checks never run a rewriting script and skip ravdo's own files

Status: accepted

**Context.** RV-353 gave the stack presets a `format_check`. A Node `format` script rewrites files and its scope is unknown, and a fresh project failed real ruff and prettier on ravdo's own files.
**Decision.** The Node check runs `format:check`, or `prettier --check` when the project's prettier use is plain; with any other `format` script it prints a note and passes. The Python helper leaves `.ravdo/` out of formatting. The Node helper's own prettier run also leaves out the board, the records, the charter, `AGENTS.md` and `CLAUDE.md`.
**Consequences.** A project with a custom format script has no format gate until it adds `format:check`. Alternatives not taken: fail until configured (a new install could fail at once), or leave out only `.ravdo/` (prettier would rewrite files that ravdo's tools write).
**Update 2026-12-23.** RV-378: the check still passes with a custom `format` script, but its result line now names `format_check` as not configured instead of saying `All checks passed.` (decided by the human in the task).
**Links.** RV-353, CIR-0256, CDR-0033, RV-378
**Acceptance.** Accepted as built by the human 2026-12-23, before the merge (interactive decision).
