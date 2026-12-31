# Final pilot adjudication protocol

## Preconditions

No adjudication may start until both independent submissions are complete, qualified reviewers and a separate qualified adjudicator are approved, the statutory reference is approved and pinned, and privacy/access approvals permit the work. The eight-case pilot is exploratory; it cannot establish statistically generalisable performance.

## Independent receipt and preservation

The coordinator assigns distinct reviewer codes and receives each file separately. Before validation, compute SHA-256 and preserve each original as immutable input in access-controlled storage. Never expose one reviewer’s submission to the other before both are locked. Run `evaluation/pilot_annotation_submission.py` against the frozen packet hash, schema, and approved section registry. The tool emits validation metadata only; it does not repair files, merge labels, or create adjudicated output.

## Comparison and adjudication

After independent submissions are locked, compare each case’s proposed section/subsection set, classifications, narrative evidence, missing elements, contradictory facts, confidence, and insufficiency decision. Preserve exact originals and a separate comparison artifact. Record agreement before adjudication; do not treat absence as an explicit `NOT_SUPPORTED` classification. Send disagreements to a separate qualified adjudicator. The adjudicator documents each decision and rationale in a new record that cites both original submission hashes and the approved statutory reference. Unresolved disputes remain unresolved; no majority vote or model output silently resolves them.

## Agreement reporting

Only after actual independent annotations arrive, calculate the metrics specified in `PILOT_INTER_ANNOTATOR_AGREEMENT_PLAN.md`: exact-set and set-plus-classification agreement, per-section categorical agreement including a comparison-only NOT_RAISED state, raw agreement and Cohen’s kappa where defined, binary insufficient-information agreement, and symmetric provision overlap. Report denominators and prevalence; use N/A for undefined quantities. Do not calculate these from templates or synthetic test data. Eight selected cases are too few for strong generalisation claims.

## Output integrity

Keep separate immutable files for Annotator 1, Annotator 2, comparison, adjudicator record, and final adjudicated labels. Each adjudicated row must cite original hashes, packet version/hash, adjudicator code, approved reference and rationale. Dataset split remains `NOT_CREATED` until a larger source-backed set and leakage-safe split plan are approved.
