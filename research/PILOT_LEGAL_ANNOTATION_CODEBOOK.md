# LawAid pilot legal annotation codebook

## Status and scope

Preparation document for the eight-case BNS provision-identification pilot. No labels have been assigned. Annotation must not begin while readiness status is **HOLD**. This codebook does not approve reviewer access, provide legal advice, or determine guilt.

The task is to identify Bharatiya Nyaya Sanhita, 2023 provisions that are **supported, conditional, not supported, or not determinable from the supplied complaint-time narrative**, using only the narrative and one approved, pinned statutory reference. The packets contain judgment-derived complaint-time summaries; original FIR documents were not separately obtained. Do not describe them as verbatim FIRs.

## Required record fields

### Case and reviewer identity

- `case_id`: neutral packet ID only.
- `packet_version`: `v2` for this pilot.
- `packet_sha256`: exact hash of the packet copy supplied to the annotator.
- `annotator_code`: anonymous reviewer code supplied by the coordinator. Do not write a name, email, employer, or other direct identity in the annotation record.
- `record_type`: `independent_annotation`. Adjudication uses a separately typed record and must not replace this submission.

### Pinned statutory reference

Record the approved citation, edition/version, and SHA-256 of the statutory text actually used. Annotation cannot start until the reference has been independently verified and approved. The local enriched corpus is not itself proof that the statutory text is authoritative or current.

### Proposed provision entry

For each provision considered, record:

- `section_number`: section number only, as printed in the approved text.
- `subsection`: subsection/clause separately, if applicable.
- `provision_title`: exact title verified against the approved statutory reference; do not copy a title from memory or model output.
- `classification`: one of the four values below.
- `supporting_evidence`: exact quotation from the supplied narrative and the sentence/fact locator. Do not add information from outside the packet.
- `ingredient_reasoning`: concise explanation connecting the quoted fact(s) to the statutory ingredient(s), not just the offence label.
- `missing_elements`: elements or facts not established by the narrative.
- `contradictory_or_limiting_facts`: facts that narrow, qualify, or conflict with the proposed provision. Use an empty array when none is identified; do not infer that none exist outside the narrative.
- `confidence`: HIGH, MEDIUM, or LOW, with rationale in `reasoning`.
- `reasoning`: concise explanation, including assumptions avoided and any condition that would change the classification.
- `condition`: required when classification is CONDITIONAL; name the unresolved factual or legal condition.

### Classification values

1. **SUPPORTED** — If the narrative allegations are assumed true solely for this coding task, the described facts directly support the material elements of the provision under the approved text. This is not a finding that the allegation is true, that the provision is ultimately chargeable, or that anyone is guilty. Cite each relevant element and flag any untested exception or limiting fact.
2. **CONDITIONAL** — The provision may be supported only if a specific missing or uncertain fact/legal condition is established. State the condition explicitly. Do not silently assume it.
3. **NOT_SUPPORTED** — The supplied narrative does not support the provision’s material elements, or a required element is absent/contradicted in the supplied text. This does not mean no offence occurred; it describes only the narrative-to-provision support.
4. **INSUFFICIENT_INFORMATION** — The narrative lacks enough information to decide whether the provision is supported. Use when a reasoned classification cannot be made without guessing; list exactly what is missing. This may be used on a provision entry and/or as the overall case flag.

Do not use `NOT_SUPPORTED` as a substitute for uncertainty. Use `CONDITIONAL` when a concrete condition can be named; use `INSUFFICIENT_INFORMATION` where the available narrative cannot resolve the issue. A provision must not be marked SUPPORTED merely because the incident resembles an offence category.

### Overall case assessment

- `proposed_provisions`: all provisions the annotator actually considered, including plausible alternatives that are conditional, unsupported, or insufficiently described. Do not attempt an exhaustive list of every BNS section.
- `provisions_not_determinable`: candidate provisions whose status cannot be resolved, each with a reason and missing information.
- `additional_facts_needed`: focused facts that would resolve a material uncertainty; never request source identities or public-record searches.
- `overall_insufficient_information`: true when the narrative as a whole does not support a reliable provision assessment; false when the annotator can provide a reasoned assessment, even if some provisions remain uncertain.
- `overall_comments`: brief comments on ambiguity, overlaps, or limitations.

## Multi-offence, overlap, and severity rules

- Record separate provisions for distinct alleged acts when their elements may differ. Do not collapse a sequence into one label merely because it is one incident.
- A more serious provision is not presumed from a serious outcome. Record intent, causation, weapon, injury, and other required facts only when stated. If a required ingredient is absent or uncertain, classify accordingly.
- Where provisions may overlap, record each considered candidate and explain the potential overlap/relationship in reasoning. Do not resolve doctrinal questions by intuition; mark conditional/insufficient and refer to the qualified adjudicator.
- Do not treat absence of detail as proof that an element did not occur. State whether it is missing, contradicted, or affirmatively not supported by the narrative.
- For non-criminal, civil, or unclear conduct, do not force a BNS section. Mark overall insufficiency where warranted and explain the apparent boundary without making a merits decision.
- Do not copy police, court, charge-sheet, source-mapping, or AI-proposed sections. The current packets intentionally do not provide them.

## Confidence scale

- **HIGH:** the supplied facts and approved statutory text map clearly to the stated classification; no material element is being assumed. High confidence is not certainty or guilt.
- **MEDIUM:** a plausible interpretation exists but a meaningful ambiguity, overlap, or element question remains.
- **LOW:** important facts or legal interpretation are uncertain; use conditional/insufficient classifications and explain why.

Confidence expresses confidence in the annotation judgment, not confidence that the alleged facts are true.

## Local corpus and statutory-reference limitation

The project’s validator uses `ai/rag/data/processed/bns_sections_enriched.json` (358 rows; recorded local SHA-256 `7ed4733180adca2b8e374a25f2321212e4cfb4df6b7024e33d20f2a167f09137`). `research/BNS_SOURCE_PROVENANCE.md` and `research/BNS_CORPUS_AUDIT.md` state that the intended statutory source/version and transformations remain incompletely established and that the local audit is not a complete independent comparison against a pinned official edition. Therefore this file must not be represented to reviewers as the approved statutory text until the Step 2 provenance and legal verification dependency is resolved. The statutory-reference fields in each real submission must identify the separately approved source.
