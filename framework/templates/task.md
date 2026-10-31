# Task template

Create tasks through `.ravdo/ravdo backlog task create`, never by assigning file ids.
Replace angle-bracket values. Use configured roadmap categories and lanes from `ravdo.toml`.
Task ids and roadmap ids are separate: the CLI assigns the former.

```markdown
## Objective
<One observable outcome and who benefits.>

## Why (user value)
<The problem this slice solves.>

## Scope
<Included behavior, files or boundaries.>

## Out of scope
<Explicit exclusions; follow-up tasks rather than scope growth.>

## Verification
<Failing test first, relevant full suite, check command and human inspection if needed.>

## Decisions
<Applicable ADR/CDR ids and repository-relative paths; unresolved questions if any.>
```

Pass the filled description with actual newlines as `--description`. Add each observable
criterion with a separate `--ac`. Set `-m <milestone-id>`, `-l P1,size-S,lane-<configured-lane>`
and `--priority medium` as appropriate. Add `--depends-on <returned-task-id>` for real
prerequisites; omit for independent tasks. Create prerequisites first. Human-only judgment
uses `lane-human`; unresolved choices also use `needs-decision` with a question and options.

Example shape (replace placeholders before running):

```text
.ravdo/ravdo backlog task create "[<CATEGORY>-001] First usable outcome" --description "<filled description>" -m <milestone-id> -l P1,size-S,lane-<lane> --priority medium --ac "<observable result>" --ac "<verification result>"
```

Read back with `.ravdo/ravdo backlog task <task-id> --plain`, then run `.ravdo/ravdo ready`.
When claiming work, set status and assignee through `backlog task edit` and add the plan with
`--plan`. Check completed criteria with `--check-ac <index>` and append real results with
`--append-notes`; workers leave status In Progress for the coordinator.
