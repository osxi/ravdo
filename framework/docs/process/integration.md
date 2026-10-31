# Integration: decision review

Reading tier: coordinator.

These decision steps are the RV-37 portion of the integration playbook. RV-11 supplies the
wider merge, verification, telemetry and cleanup procedure.

Before accepting a worker's slice, review its handoff's **CDR candidates** section, including
an explicit “None”. For each candidate, record a disposition and reason in the task's
integration notes and the CIR's coordinator integration notes:

1. **Promote** a consequential choice: draft a proposed ADR or CDR with
   `.ravdo/ravdo records new <adr|cdr> "Title"`, carry over rationale and evidence, and link
   the record, candidate and task. Keep it proposed until the human accepts it through the
   [decision flow](decisions.md#proposed-to-accepted).
2. **Dismiss** with a reason, such as an existing accepted record already covering the choice
   (link it), or the choice being a routine implementation detail. Do not silently drop a
   candidate or claim dismissal is human acceptance.
3. For a promoted record, present the proposal to the human. Record acceptance or rejection
   in the record and task; at acceptance file follow-up tasks with criteria and milestones.
   Keep dependent work waiting while the proposal is unresolved. A proposed record waiting
   on the human is a [fork gate](gates.md#when-a-gate-is-due).
4. Run `.ravdo/ravdo records sync`, `.ravdo/ravdo records check` and `.ravdo/ravdo ready` to
   refresh the index, tracker links and pending-decision view. Record remaining human decisions
   explicitly in the integration notes.
