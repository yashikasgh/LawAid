# Blinded pilot annotation instructions

## Scope

You are reviewing one anonymized narrative and its listed source-derived facts. The packet intentionally omits source captions, courts, URLs, FIR identifiers, source-section mentions, retrieval output, and the other reviewer’s work. Do not request or search for the internal source mapping during initial annotation. Do not use model predictions or retrieved candidates.

These records are allegations or summaries, not findings that an offence occurred or that anyone is guilty. Annotate the alleged facts and the applicable BNS provisions under the agreed benchmark target. Do not infer a BNS section from an original FIR section, case title, or another source clue. Keep non-BNS enactments separate and out of BNS provision fields.

## Required reviewer qualifications and conduct

Reviewers must have legal expertise in Indian criminal law and be able to interpret BNS elements, exceptions, and relevant enactments. A qualified legal adjudicator is required for disagreements and uncertain scope. Use only the supplied packet and an independently authorized copy of the BNS text. Do not communicate proposed labels with the other reviewer before both submissions are locked.

## How to fill each JSONL record

- `case_id`: leave unchanged.
- `complaint_narrative` and `relevant_facts`: read-only. Do not add facts, identify parties, or rewrite the narrative in the annotation response.
- `missing_information_notes`: identify facts needed to distinguish plausible provisions or decide whether a provision applies. Leave an empty string if no material gap is identified.
- `applicable_provisions`: replace `null` with an array. Each proposed provision must be an object with `section_identifier`, `section_title`, `supporting_facts` (array), and `legal_reasoning` (non-empty string). Explain every proposed provision from the supplied facts and statutory elements. Do not use similarity scores or another system’s output as support.
- `uncertainty_notes`: record ambiguity, contested facts, chronology, or unresolved elements. Do not force a conclusion.
- `insufficient_information`: set `true` only when facts do not permit a responsible determination; otherwise set `false`.
- `alternative_interpretations`: record plausible competing legal readings and the facts that would distinguish them; use an empty array if none.

An empty provision array does not itself mean a non-criminal case. Explain whether the case is outside BNS scope or the facts are insufficient. Preserve uncertainty. If different offences arise from separate alleged acts, annotate each supported BNS provision independently.

## Independent submission and blinding

Complete only your assigned file (`annotator_1.jsonl` or `annotator_2.jsonl`). Keep case IDs and packet facts unchanged. Do not inspect the other file, comparison output, E1–E4 artifacts, original judgments, source mapping, or recorded source sections before submission. Submit the completed JSONL to the benchmark custodian, who will lock both files before comparison. Annotator identity and submission timestamp should be recorded by the custodian outside the packet.

## Adjudication

After both files are locked, the custodian may run `evaluation/annotation_comparison.py`. Its output preserves each original response and flags differences; it never selects a label. A legal adjudicator reviews each disagreement and records a final BNS section/title, rationale, uncertainty disposition, adjudicator ID, and date in a separate adjudication record. Keep both original submissions unchanged. Agreement between reviewers is not automatically a gold label: the adjudicator must confirm the final record. Only the human adjudicator may set `finalized_by_human=true` and later import final sections into `gold_bns_sections` with `label_origin="human_adjudication"`.

## Source and privacy limits

The packet uses anonymized paraphrases from public court materials, but a narrative can still be re-identifiable from unusual events or amounts. Do not add personal details. The internal source mapping is restricted to the benchmark custodian and authorized legal adjudicator. Flag any re-identification risk or material source-to-narrative mismatch before annotation; do not silently edit the packet.
