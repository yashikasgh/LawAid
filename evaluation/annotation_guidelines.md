# Evaluation annotation guidelines

## Unit of annotation

One case is one incident narrative. Annotators assign section numbers at the parent BNS section level. A parent section is counted once even when evidence refers to multiple clauses under it.

## Supported

Use `expected_supported` only when the incident text explicitly supplies the material facts for the core offence elements. Do not infer identity, intent, property value, injury severity, relationship, location, or other facts absent from the narrative.

## Uncertain

Use `expected_uncertain` when a section is plausibly relevant but an explicit statutory prerequisite or distinguishing fact is absent or ambiguous. Keep the parent offence in `expected_supported` when its core elements are established and put only the uncertain branch in `expected_uncertain` when the data model can represent that distinction.

## Not supported and negative cases

Do not list a section in either expected array when its material elements are contradicted or absent. A non-criminal incident should have empty expected arrays. False-positive retrieval candidates belong in predictions/audits, not in ground truth.

## Review and disagreement

Every new case should record a stable ID, category, source scenario ID if derived from a template, annotator, independent reviewer, review date, and adjudication note. Two legal annotators should label independently; disagreements should be adjudicated against the statutory text and recorded before a case is included in the scored benchmark. Draft or unreviewed cases must not be mixed into scored metrics.

Use `annotation_tracking_template.csv` to retain both annotators' independent labels, reviewer, review state, adjudicated labels, and source scenario ID. `dataset_tools.py` validates schema and section-label shape, audits normalized duplicate narratives, and only drops exact duplicate labels; conflicting duplicates raise an error. Its stratified splitter refuses unreviewed data and categories with fewer than two reviewed cases. It never writes or infers labels. The current pilot can be structurally validated, but cannot be split as a reviewed benchmark because its human-review fields are absent.

## Current benchmark limitation

The checked-in 30 cases have one case per category and do not include annotator identities, independent-review fields, or adjudication history. The existing set is suitable for regression tracking, not category-level generalization claims. Expansion requires independent, reviewed cases rather than automatic paraphrases with inherited labels.
