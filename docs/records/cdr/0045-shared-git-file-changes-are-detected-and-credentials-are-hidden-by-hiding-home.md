---
id: decision-cdr-45
title: 'CDR-0045: Shared git file changes are detected and credentials are hidden by hiding home'
date: '2026-12-23'
status: accepted
---

# CDR-0045: Shared git file changes are detected and credentials are hidden by hiding home

Status: accepted

**Context.** CDR-0035 shipped the worker sandbox with a gap: a single file is held only until the host replaces it. A worker command already running could then write `HEAD`, the index or a packed ref, or read a replaced credential file such as `~/.claude.json`.
**Decision.** Credentials: hide the whole home folder from the worker's shell and show its other entries at launch again. Git files: detect, not prevent. Every `ravdo worker` command compares them with git's logs, the tags recorded at launch and the files of the main checkout, and warns.
**Rationale.** A mask on a folder survives a replacement; one on a file does not. `.git` cannot be closed as a whole, but its logs folder stays held.
**Alternatives.** A clone per worker (passed over in CDR-0035); refusing on a finding, which would block ordinary use such as `git add -p`; a mask for each credential file, which is the gap itself.
**Consequences.** A shell write to home or the main checkout may seem to work but is dropped, where it failed before. What is added to home after launch is not visible to that worker. A person sees some warnings they caused. A change that is committed before the next `ravdo worker` command goes unnoticed.
**Evidence.** Live run with and without the change, 2026-12-23: the replaced synthetic credential was readable without it and hidden with it, and the git holds stayed. Not tried: the git race with a live worker, and an interactive worker with home hidden.
**Links.** RV-364, CDR-0035, ADR-0008
**Acceptance.** Accepted by the human 2026-12-23 (interactive decision, before the merge), after being told that a write to home is dropped without an error and that no interactive worker had run with it yet.
