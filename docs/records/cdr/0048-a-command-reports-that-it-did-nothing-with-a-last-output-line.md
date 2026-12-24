---
id: decision-cdr-48
title: 'CDR-0048: A command reports that it did nothing with a last output line'
date: '2026-12-23'
status: accepted
---

# CDR-0048: A command reports that it did nothing with a last output line

Status: accepted

**Context.** The human decided that a job that did nothing passes and is named on the result line of `check` (RV-378). A preset wrapper needs a way to say so, and it ends with the exit status of the real tool.
**Decision.** A command reports a skip by exiting 0 with `ravdo-skip: <reason>: <detail>` as the last line of its output. The result line groups the jobs by reason. A nonzero exit fails whatever was printed.
**Rationale.** The tool's own exit status passes through, every check runner already writes the log, and a project's own command needs only one `echo`.
**Alternatives.** A reserved exit code, which a real tool may use; a file named by an environment variable (CDR-0030), which a test suite that runs a wrapper would inherit; a new field in the runner protocol, which breaks outside runners.
**Consequences.** The line is a public contract. A command that joins several tools is judged by its last line only. A runner must add nothing to a log.
**Evidence.** `test_check_skips.py`, on all three runners.
**Links.** RV-378, RV-379, CDR-0033, CDR-0034
**Acceptance.** Accepted by the human on 2026-12-24 as built (interactive decision).
