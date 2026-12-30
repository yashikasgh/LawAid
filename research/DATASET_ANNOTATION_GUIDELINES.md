# LawAid BNS benchmark annotation guidelines

## Purpose and label unit

This benchmark measures retrieval of relevant Bharatiya Nyaya Sanhita (BNS) provisions from informal complaint narratives. A gold label is a BNS section number plus the exact title from the approved, versioned corpus snapshot. Annotators identify provisions supported by the alleged facts; they do not decide guilt, credibility, or final legal outcome. The benchmark is retrieval research, not legal advice.

## Case preparation

Use synthetic or authorized, de-identified narratives. Record the source, authorization/de-identification basis, language, and any transformation in `data_source` and `data_provenance`. Preserve the narrative as presented to the retrieval system. Record concise atomic facts in `relevant_facts`; do not add facts inferred from an offence label. Assign a broad `offence_category` and optional secondary tags only as organizational metadata.

## Mapping facts to one or more BNS provisions

1. Read the entire complaint and separate alleged acts, actors, intent-related facts, harm, property, timing, and relationships where stated.
2. Consult the fixed BNS corpus edition and the statutory text. Match each proposed provision to the alleged facts and note the elements that are supported, absent, or uncertain.
3. Record the exact section number and canonical title in `gold_bns_sections`. Keep the short explanation in `annotation_rationale`; cite relevant facts in ordinary language, without inventing an element or treating a model prediction as evidence.
4. When multiple distinct alleged offences are supported, include each applicable provision. Do not force a single label merely because a dataset field or retrieval system prefers one result. Avoid duplicate section labels.
5. If facts are insufficient to select a provision, leave final gold labels empty, set `insufficient_information` to true, and explain the missing facts in `ambiguity_or_uncertainty_notes`. Candidate provisions that remain plausible belong in `uncertain_bns_sections`, never in final gold labels before adjudication.

## Ambiguous, incomplete, or non-criminal narratives

Use ambiguity notes to state what is unclear and which additional facts would change the mapping. Do not resolve ambiguity by assuming unstated intent, force, consent, ownership, or injury. For a complaint that is clearly outside BNS criminal provisions, leave gold labels empty and explain why in the rationale/notes; use a reviewed `offence_category` such as `non_criminal` only after human review. If the complaint is merely too incomplete to decide, mark insufficient information rather than non-criminal. Both cases remain useful evaluation outcomes, but retrieval metrics must define their treatment in advance.

## Independent review and adjudication

Two annotators independently review every candidate case without seeing each other’s proposed labels or system rankings. Each records their own proposed section numbers and rationale in `annotator_reviews`. Only after both reviews are complete should a qualified adjudicator compare them. Resolve disagreements by returning to the corpus text and the alleged facts; record the disposition and rationale. If uncertainty remains, retain it explicitly and do not force consensus. Set `annotation_status` and `adjudication_status` to `adjudicated` only after this process; only then may `gold_bns_sections` contain final labels. Store stable pseudonymous annotator IDs, not personal details.

Legal expertise is required to interpret statutory elements, exceptions, applicability, and whether a fact pattern supports a provision. A data curator may check formatting and provenance but must not decide legal labels unless appropriately qualified and assigned as an annotator/adjudicator.

## Leakage prevention and split assignment

Assign splits by `case_family_id`, not by individual row, so paraphrases, translations, repeated incidents, or templates from one source remain in one partition. Freeze the corpus version and label protocol before assignment. Keep the locked test narratives and labels access-controlled; do not use them to tune prompts, query expansion, thresholds, ranking, or error-driven heuristics. Development examples may support iteration. Record split manifest checksums and any later changes. Near-duplicate screening is a flag for human review, not an automatic decision to remove data.

## Quality control and validator

Use `evaluation/datasets/schema.json` for structural shape and `evaluation/benchmark_dataset.py` for cross-record checks, canonical section/title matching, duplicate IDs/narratives, and adjudication constraints. The validator never creates or repairs labels. Run:

```powershell
venv\Scripts\python.exe -m evaluation.benchmark_dataset evaluation/datasets/template.jsonl
```

For a final benchmark run, additionally pass `--require-adjudicated`. Keep source/provenance and annotation decisions versioned with the dataset.
