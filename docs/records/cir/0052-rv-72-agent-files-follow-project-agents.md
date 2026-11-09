---
id: doc-cir-52
title: 'CIR-0052: RV-72 Agent files follow project agents'
type: other
created_date: '2026-11-08'
---

# CIR-0052: RV-72 Agent files follow project agents

Status: done 2026-11-08 · Tasks: RV-72 · Decisions: none · Commits: merge of feat/rv-72-agents-files

**Scope / outcome.** `[project] agents` now decides which agent files are installed: CLAUDE.md and the Claude worker permission file only with claude, the Codex rules file only with codex. AGENTS.md is shared and always written. Upgrade keeps the same set, and `worker launch` refuses a provider that is not in agents instead of crashing on its missing permission file. Projects without the key default to both agents, so existing installs are unchanged.

**Changes** (significant only). init.py (`AGENT_FILES`, `agent_files()`, `skipped_framework_files()`; CLAUDE.md block only for claude); install.py and upgrade.py (`copy_framework` takes agents); worker.py (launch guard); AgentFilesTest in test_install.py and test_upgrade.py; a refusal test in test_worker.py.

**Verification** RED on the new install, upgrade and worker tests, then GREEN; worker test --full 47 modules OK; check --full green (60s) after merge. Not verified: interactive `--agents` prompts; a real launch against a trimmed install; upgrading a real v0.1.0 install to codex-only.

**Deviations.** An existing CLAUDE.md in a codex-only project is left as it is, block included. `preflight` still refuses a dirty CLAUDE.md for a codex-only install, because it runs before the answers. No CHANGELOG line yet: the shape check accepts only released-version sections, so it goes into RV-129.

**Discoveries and limits.** Editing agents after install has no effect until a version upgrade.

**Follow-ups** (task ids). RV-128 (re-sync agent files after editing agents; rule for a stale CLAUDE.md block), RV-129 (v0.2.0 release with the CHANGELOG line).

## Implementation notes (worker)

Worker: claude sonnet high; accepted first pass. Added the worker.py launch guard, which the task did not name.
