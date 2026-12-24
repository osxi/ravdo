---
id: decision-cdr-44
title: 'CDR-0044: No hook answers worker approvals; worker approve keeps reading the pane'
date: '2026-12-23'
status: accepted
---

# CDR-0044: No hook answers worker approvals; worker approve keeps reading the pane

Status: accepted

**Context.** RV-345 asked whether a Claude Code hook can replace reading a worker's pane for approvals. Sandboxed Claude workers (the default) and headless workers never prompt. Only Claude in Herdr with `sandbox = "off"` and Codex in Herdr can.
**Decision.** Wire no hook. `worker approve` keeps reading the pane. The prototype is removed and stays in git history (commit 638bbcb).
**Rationale.** A hook could give the allow and deny verdicts from exact input, but not answer an escalation, a folder-trust prompt or an update prompt, so the pane reader would stay. `PreToolUse` is also the wrong event: it runs before every call and denies commands the settings allow. `PermissionRequest` runs only when a dialog is due.
**Alternatives.** Wire `PermissionRequest` for unsandboxed workers with `auto = true`; turn each escalation into a refusal; start Herdr workers with never-prompt flags, which would end pane reading without a hook but lose one-off approvals.
**Consequences.** RV-344 goes ahead with its scope. Not verified: the hook in a live Claude session, the exact answer shape of `PermissionRequest`, and what Codex offers; the decision does not depend on them.
**Links.** RV-345, RV-344, ADR-0008
**Acceptance.** Accepted by the human 2026-12-23 (interactive decision), after being told the hook was not tried in a live session.
