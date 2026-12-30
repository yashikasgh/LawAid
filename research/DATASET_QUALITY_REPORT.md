# Dataset quality report

## Current result

There are no eligible case records to score or split. The candidate, development, and locked-test JSONL files contain zero rows. The annotation template is not a case. Consequently category distribution, duplicate rate, source completeness, reviewer agreement, adjudication rate, and split leakage are **not measurable**; they are not zero-valued benchmark statistics.

## Checks prepared

`evaluation/benchmark_dataset.py` checks required fields, categories and split values, canonical BNS section/title pairs, duplicate IDs and normalized narratives, near-duplicate narrative alerts, source provenance for annotated records, blinded independent-review declarations, adjudication for disagreements, human-only gold-label origin, and source/family split leakage. It does not fill or repair data. Run it over each file and use `--check-splits` when multiple partitions contain cases.

Near-duplicate alerts require human review; the similarity threshold is a screening aid and cannot establish that two cases are legally or factually equivalent. The validator cannot independently prove that a source is authentic, permissions are valid, annotations are legally correct, reviewers were truly blinded, or overlapping facts have been fully recognized. Those require source review and human oversight.

## Known limitations

- No source-backed candidate cases, reviewer records, or adjudications are available.
- The 30-case pilot lacks traceable source metadata in the repository and is excluded from this new benchmark.
- The BNS processed corpus has zero internal research-index mismatches, but official legal-text verification remains unresolved as described in `BNS_SOURCE_PROVENANCE.md`.
- Locked-test access control is procedural at present; the locked file is empty. Before populating it, place it under restricted access and ensure routine experiment invocations cannot read it.
- The proposed 45/155 split and category mix are targets only.
