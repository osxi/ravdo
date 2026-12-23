---
id: decision-cdr-36
title: 'CDR-0036: Launch holds a harmless commondir file in the shared git folder while workers live'
date: '2026-12-23'
status: accepted
---

# CDR-0036: Launch holds a harmless commondir file in the shared git folder while workers live

Status: accepted

**Context.** A `commondir` file at the top of the shared `.git` redirects git in the main checkout to another config, which can run commands. A worker could create one there.
**Decision.** Launch puts a one-line `commondir` (`./.`) there, which the sandbox denies; closing the last worker removes it. Every `ravdo worker` command stops when the content is anything else.
**Consequences.** Users see an unusual file while workers live. The spelling matters: libgit2 finds no repository with `.`, and Claude Code moves `../.git` away, so retest it on upgrades. Alternative not taken: detection only, which leaves the user's own git commands exposed.
**Links.** RV-343, ADR-0008
**Acceptance.** Accepted by the human 2026-12-23, before the merge (interactive decision).
