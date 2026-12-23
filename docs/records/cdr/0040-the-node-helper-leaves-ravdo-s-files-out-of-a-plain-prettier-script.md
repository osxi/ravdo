---
id: decision-cdr-40
title: 'CDR-0040: The node helper leaves ravdo''s files out of a plain prettier script'
date: '2026-12-23'
status: accepted
---

# CDR-0040: The node helper leaves ravdo's files out of a plain prettier script

Status: accepted

**Context.** A project script such as `prettier --write .` also rewrote ravdo's vendored files, board and records.
**Decision.** When a `format` or `format:check` script is just prettier over `.`, the node helper appends the exclusions of CDR-0034 to it. Any other script runs as written, and ravdo never touches `.prettierignore`.
**Consequences.** `.ravdo/ravdo format` and `format_check` read the same files, in existing projects too. `npm run format` run directly still reads ravdo's files. Alternatives not taken: scaffolding a `.prettierignore` (new projects only), replacing the script with a direct prettier call (drops its hooks).
**Links.** RV-357, CDR-0034
**Acceptance.** Accepted by the human 2026-12-23 (interactive decision).
