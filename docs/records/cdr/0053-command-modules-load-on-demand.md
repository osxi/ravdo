---
id: decision-cdr-53
title: 'CDR-0053: Command modules load on demand'
date: '2026-12-24'
status: accepted
---

# CDR-0053: Command modules load on demand

Status: accepted

**Context.** Every ravdo start imported about 28 modules, whatever the command. Tests, plugins and users start ravdo constantly, so the full suite came to 351 s of its 360 s limit.
**Decision.** `dispatch.py` loads a command's module through `modules.load` when the command runs. A command that can replace the framework it runs from (`upgrade`, `workflow`, `worker`) calls `modules.load_all` before it starts, and so does `check`, which fails when any module cannot be imported.
**Rationale.** A module loaded after the files were replaced would come from another version. `load_all` reads the package folder, so no list can go stale.
**Alternatives.** Python's `LazyLoader`, which reports a broken module at a random later attribute access; keeping the eager imports and cutting tests.
**Consequences.** A new command that replaces framework files must call `load_all` first. A broken module stops only the commands that use it, and `check` finds it for all of them.
**Evidence.** `test_startup.py`; `ravdo version` went from 131 to 79 ms; `check --full` from 354 to 288 s together with the other changes of RV-402; coverage of the merged code compared per module with the state before.
**Links.** RV-402, ADR-0005
**Acceptance.** The human approved RV-402 with this lever on 2026-12-24.
