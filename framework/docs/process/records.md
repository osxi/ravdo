# Records: ADR, CDR, CIR

Reading tier: worker reference (on demand).

Project memory, written with judgment, not ceremony. Files: `docs/records/{adr,cdr,cir}/NNNN-slug.md`
with a generated index (`docs/records/README.md`) and links in Backlog.md (Decisions and Documents
views).

Copyable references for the tool's built-in formats: [ADR](../../templates/adr.md),
[CDR](../../templates/cdr.md), [CIR](../../templates/cir.md). `records new` supplies numbering,
frontmatter, date, project prefix, links and index; these Markdown references are not runtime
configuration. Use the [task](../../templates/task.md) and
[handoff](../../templates/handoff.md) templates manually. Start a project with
[kickoff.md](kickoff.md).

Use [decisions.md](decisions.md) for spikes, planning proposals and human acceptance.
`.ravdo/ravdo records template spike` prints the [spike template](../../templates/spike.md)
with the project prefix for task creation. Proposed ADRs/CDRs appear as waiting on the human
in the index and `ready`; acceptance is recorded in both the record and its task.

- **ADR** (Architecture Decision Record): boundaries, persistence, consequential dependencies.
  Rare. Context, decision, alternatives, consequences.
- **CDR** (Change Decision Record): a design, product, tooling or policy choice someone could
  accidentally undo. Occasional.
- **CIR** (Change Implementation Record): one per meaningful *completed* slice: scope, changes,
  verification with real results, what was NOT verified, deviations, follow-ups (as task ids).

Investigation findings live in research notes under `docs/research/` (see
[kickoff.md](kickoff.md)). A record cites its research note by path instead of repeating the
findings, so the evidence is written once.

Create with `.ravdo/ravdo records new <adr|cdr|cir> "Title"`; `records check` runs inside `check`
and `records sync` rebuilds the index and the Backlog links. Accepted records are authoritative:
supersede (new record + `superseded by ADR-NNNN` in the old one), never rewrite. Never fabricate
verification. Workers draft CIRs in their handoff; the coordinator numbers and commits them with
`## Integration notes (coordinator)`.
