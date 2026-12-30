# LawAid BNS retrieval benchmark dataset card

## Summary

This is a planned human-annotated benchmark for retrieving BNS provisions from informal complaint narratives. The repository currently contains a structural annotation template, not a labeled benchmark. No benchmark labels, accuracy numbers, or deployment claims are made here.

## Intended use

Research comparison of retrieval methods over a fixed BNS corpus. It is not designed to determine guilt, replace legal advice, or serve as an operational police/legal decision system.

## Proposed scale and composition

Target approximately 200 reviewed cases: 45 development cases and 155 locked test cases. Sampling should cover simple single-offence, multi-offence, ambiguous/incomplete, confusable, noisy/OCR-like, non-criminal, and complex narratives. Category targets should be finalized after a pilot inventory and legal review; no category counts are asserted yet.

## Records and labels

Each record stores a complaint narrative, relevant facts, final BNS section number/title pairs, concise rationale, offence category, uncertainty notes, provenance, two independent annotator reviews, and adjudication status. A final label is eligible only after independent review and adjudication. Empty labels in the template mean “not annotated,” not “no offence.”

## Sources, privacy, and provenance

Candidate narratives may be synthetic or authorized and de-identified. Each case must declare source and provenance. Synthetic narratives still require independent legal review of the gold provisions. Do not include real personal identifiers. Annotator identities should be pseudonymous. The current corpus source and provenance limitations are detailed in `BNS_CORPUS_AUDIT.md`; the enrichment derivation and retrieval date are not established in this repository.

## Known limitations

The dataset has not yet been populated with reviewed cases. Legal interpretation can be ambiguous and may vary with facts. The current processed BNS corpus has been checked for internal/index consistency, but this is not an independent verification of every statute line against a current official publication. The proposed 45/155 split and category coverage are planning targets only.

## Governance

Follow `DATASET_ANNOTATION_GUIDELINES.md`. Use two independent annotators and adjudication for disagreements, keep a split manifest, and group related/paraphrased cases by family to prevent leakage. Validate JSONL with the provided validator before any experiment.
