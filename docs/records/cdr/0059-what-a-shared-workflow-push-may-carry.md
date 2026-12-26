---
id: decision-cdr-59
title: 'CDR-0059: What a shared workflow push may carry'
date: '2026-12-26'
status: proposed
---

# CDR-0059: What a shared workflow push may carry

Status: proposed

**Context.** RV-414: with `shared_main` and a separate workflow repository, `worker finish` pushes the code first and the board after it. The workflow folder may also hold unpushed commits to other files, such as `ravdo.toml` or process docs, and the code checkout may hold unpushed code. ADR-0012 says what launch and `worker commit` refuse, but not what a finish does whose code has landed already.
**Decision.** Finish pushes the other workflow files that its full check ran with, and stops on ones committed later. Launch and `worker commit` stop on them. Unpushed code commits stop launch and `worker commit` too.
**Rationale.** The full check used those settings, and a finish whose code has landed must be able to end. The board must not get ahead of the code (ADR-0009 point 6).
**Alternatives.** Push such files always; refuse them always, which leaves finish half done; look for unpushed code only in `worker commit`.
**Consequences.** When two clones both changed such files, their merge is pushed though the full check ran with one side alone. A coordinator with local code commits lands or pushes them before the next launch.
**Evidence.** `test_worker_shared_linked.py`: `test_the_workflow_files_that_the_check_ran_with_go_along`, and the tests named `test_workflow_files_committed_after_...` and `test_unpushed_work_...`.
**Links.** RV-414, ADR-0009, ADR-0012
**Acceptance.** Pending the human: it goes beyond the answers given for batch 19.
