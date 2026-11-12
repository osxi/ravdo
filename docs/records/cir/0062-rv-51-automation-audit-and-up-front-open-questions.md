---
id: doc-cir-62
title: 'CIR-0062: RV-51 Automation audit and up-front open questions'
type: other
created_date: '2026-11-11'
---

# CIR-0062: RV-51 Automation audit and up-front open questions

Status: done 2026-11-11 · Tasks: RV-51 · Decisions: none · Commits: de24820, merge a6fef6b

**Scope / outcome.** Every question is asked up front: unanswered open questions on a task show in `ready` and in the approval table, and `worker launch` refuses the task until each one is answered or deferred. Workers no longer ask questions during a wave. A new audit table lists every process step as automated, to automate (with a task) or intentionally manual (with a reason).

**Changes** (significant only). New `open_questions.py` reads the checkbox lines under `## Open questions`: `[ ]` is open, `[x]` answered, `[~]` deferred. `ready` prints each open question under its task and a count in the summary line; `--brief` marks the task. `worker launch` refuses before any Herdr call (`task_title` became `fetch_task`). The task template gets the section. delegation.md and wave.md add an Open questions column and the rule "Questions are asked up front". The worker contract says to record a choice under Deviations, take the safest in-scope option, and stop only for a blocking human decision. New `automation-audit.md`.

**Verification** Worker: RED captured (ImportError, and launch returned 0 for a task with an open question); the touched suites pass under `--full`; `check --jobs 4` green. Coordinator: `worker finish RV-51` ran `check --full`: All checks passed. Not verified: a launch refusal on live Herdr with a real Backlog.md task.

**Deviations.** The refusal is unconditional (no policy key); marking a question `[~]` is the operator's override. No command renders the approval table, so that change is docs plus `ready` output. The worker's F1–F6 placeholders were replaced with RV-138..RV-143. Provider/model/effort: claude/sonnet/medium (claim commit after f20bfe5).

**Discoveries and limits.** RV-143 (read the CI run after a push) overlaps the documentation task RV-80.

**Follow-ups** (task ids). RV-138, RV-139, RV-140, RV-141, RV-142, RV-143.
