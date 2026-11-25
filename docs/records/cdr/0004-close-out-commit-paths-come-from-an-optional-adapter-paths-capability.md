---
id: decision-cdr-4
title: 'CDR-0004: Close-out commit paths come from an optional adapter paths capability'
date: '2026-11-24'
status: accepted
---

# CDR-0004: Close-out commit paths come from an optional adapter paths capability

Status: accepted

**Context.** `worker finish` committed close-out edits only under the constant paths `backlog` and `docs/records`, so a project whose board or records live elsewhere got none of its own committed (RV-148). ADR-0007 lets a v1 profile document optional capability fields.

**Decision.** The board and records adapters may each return an optional `paths` list of project-relative paths in their `capabilities` answer. `worker finish`, `close` and `commit` commit only those paths. An adapter that omits `paths` falls back to its own seam's default (board `backlog`, records `docs/records`). The paths are resolved before anything changes. A missing or broken selected adapter, or an absolute, `..` or backslash path, stops the command. The bundled backlog-md and markdown records adapters advertise their defaults. No protocol version bump.

**Consequences.** Existing adapters keep working unchanged. An adapter that keeps files elsewhere must advertise them, or they stay uncommitted (they are still named). Finish now runs two capabilities calls before the merge. Alternatives considered: a new `paths` verb (an extra call and a required-verb question); ravdo.toml keys (duplicating what the adapter knows); keeping the constant (fails RV-148).

**Links.** ADR-0007, RV-148, RV-147, framework/lib/ravdo/worker_finish.py (`board_paths`), tests/test_worker_finish.py, framework/docs/process/plugins.md, framework/docs/process/records.md.

**Acceptance.** Proposed by the coordinator 2026-11-24 at the RV-148 integration. Accepted by the human 2026-11-24 (coordinator prompt, after live use on the RV-78 and RV-91 integrations). Follow-ups: RV-151, RV-152.
