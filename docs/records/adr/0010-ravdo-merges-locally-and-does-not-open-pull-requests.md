---
id: decision-adr-10
title: 'ADR-0010: ravdo merges locally and does not open pull requests'
date: '2026-12-24'
status: accepted
---

# ADR-0010: ravdo merges locally and does not open pull requests

Status: accepted

**Context.** `worker finish` moves the local main branch to a checked commit (CDR-0049) and can push it.
A project whose main branch accepts only pull requests cannot use that. On 2026-12-23 the human put
such projects in scope for a decision; nobody has asked for it yet (RV-391).

**Decision.** ravdo stays with local merges, and the README and the guide say so. Someone who may push
to the protected branch, such as an administrator, can use it as it is.

**Alternatives.**

- `worker finish` opens a pull request and a second command closes out after the merge: the most
  complete, but several slices, a login for the Git host, and code for each host.
- ravdo runs the full check and leaves a branch to push; a person does the rest: smaller, and the first
  one to look at if this is reopened.

**Consequences.** Projects that accept only pull requests cannot finish a slice with ravdo. A request
from a user reopens the decision.

**Links.** RV-391, CDR-0049, ADR-0009 (point 7)
**Acceptance.** Accepted by the human on 2026-12-24 (interactive decision).
