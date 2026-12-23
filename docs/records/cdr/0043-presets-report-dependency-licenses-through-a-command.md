---
id: decision-cdr-43
title: 'CDR-0043: Presets report dependency licenses through a command'
date: '2026-12-23'
status: accepted
---

# CDR-0043: Presets report dependency licenses through a command

Status: accepted

**Context.** The licensing check judged registered files only, not the dependencies a package manager installs. ravdo keeps only the preset's name after init.
**Decision.** A preset may set the optional `[commands].licenses`, which prints each dependency's declared license as JSON; the licensing check applies the allowlist. An unknown license, and a command that cannot list every dependency, fail the check. The default allowlist gains ISC.
**Consequences.** Only the Node preset sets it, for npm lockfiles; a pnpm, yarn or bun project with the check on fails until it removes the key. Existing projects add the key by hand, and a list already in `ravdo.toml` does not change. Alternatives not taken: a field in the preset's `describe` result (read once, at init), a new adapter verb, or a warning for package managers it does not cover. Tried on a real npm project: 166 dependencies, 8 refused without ISC and 2 with it.
**Links.** RV-56
**Acceptance.** Accepted by the human 2026-12-23 (interactive decision).
