# Dataset quality report

## Current pilot

The intake has 15 source-backed records: 11 provisional packeted candidates and 4 held/special-review cases. Candidate IDs are unique; source IDs map one-to-one to source-case units. The intake groups connected petitions arising from one FIR as one case. All 11 candidates have empty gold labels, `label_origin=pending`, and `split=unassigned`. No independent review or adjudication has been completed.

Both annotator packets contain the same 11 neutral IDs, narratives, and facts. Their annotation fields are null. Packet tests check source URL/title/court/FIR and source-section mentions are absent, and check all listed source section tokens do not occur in the packets. This is a code-level leakage check, not a guarantee against inference from facts or outside knowledge.

The validator reports 11 structurally valid candidate records. Category distribution is still `pending`; no category has been legally assigned. No development/test leakage analysis is applicable yet because no split is assigned. Near-duplicate checks should be rerun after any narrative edits or new case import.

## Quality boundaries

- The public source metadata and summaries were preserved from the supplied intake but not independently fetched or authenticated in this task.
- The candidate narratives are paraphrases of court summaries, not independently reviewed original complaints. A privacy/legal custodian must approve fidelity and re-identification risk before distribution.
- Source-reported FIR/judgment sections are stored only in the restricted internal mapping and are not gold labels.
- Packet equality and blank-field checks cannot prove that annotators remain blind after external sharing; packet-only distribution and secure submissions are required.
- The comparison tool preserves submissions and flags differences; it never decides legal labels. Only a human adjudicator may finalize them.
