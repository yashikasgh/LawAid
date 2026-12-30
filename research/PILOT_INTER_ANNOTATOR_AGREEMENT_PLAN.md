# Inter-annotator agreement plan — eight-case pilot

## Status

Method plan only. No independent annotations exist, so no agreement statistic has been calculated. Eight cases are a workflow pilot and cannot establish statistical generalisability or stable category-level performance.

## Pre-analysis controls

- Lock the packet version/hash, approved statutory reference/version/hash, codebook, classification definitions, and case IDs before annotation.
- Two reviewers annotate independently. Do not discuss cases or expose one submission to the other before both are locked.
- Preserve both original submission hashes and timestamps. Do not resolve differences before computing agreement.
- Freeze the metric definitions below before inspecting outcomes. Report the number of cases/sections and class prevalence alongside all statistics.

## Agreement measures

### 1. Exact-set agreement

For each case, compare the set of proposed BNS section identifiers (base section plus subsection where annotated). Report:

- Exact section-set agreement: both sets are identical.
- Exact section-and-classification agreement: both section identifiers and each provision’s categorical classification match.
- Case count and numerator/denominator (maximum eight).

Do not count a section absent from one reviewer’s response as the same as a `NOT_SUPPORTED` label. Absence means not proposed; the explicit classification means considered and rejected/limited.

### 2. Per-section agreement

Construct a comparison universe from the union of sections proposed by either reviewer for each case. For each case-section pair, compare the categorical values `SUPPORTED`, `CONDITIONAL`, `NOT_SUPPORTED`, `INSUFFICIENT_INFORMATION`, and `NOT_RAISED` (the last is a comparison-only state when one reviewer did not propose the section; it is not an annotation codebook value). Report the full confusion table and raw agreement.

For the same union-of-proposals universe, calculate **Cohen’s kappa** for the nominal categorical classification, with `NOT_RAISED` included as a distinct comparison state. Cohen’s kappa assumes two independent raters, a defined shared unit, and mutually exclusive categories. Those assumptions fit the two-reviewer nominal status comparison, but prevalence and the small, selected section universe can make kappa unstable or misleading. Report category counts and raw agreement next to kappa; do not interpret a low/high value without those counts. If a category has no observations or the statistic is undefined, report that fact rather than substituting a value.

Also report binary case-level agreement and Cohen’s kappa for `overall_insufficient_information` (true/false). State if one class is rare or kappa is undefined.

### 3. Pairwise precision, recall, and F1 between annotators

These are symmetric inter-annotator overlap summaries, not accuracy against gold. Compute section-ID precision, recall, and F1 with annotator 1 as reference and annotator 2 as prediction, then swap roles and report both directions or their macro-average. Report separately for:

- `SUPPORTED` sections only.
- `SUPPORTED` plus `CONDITIONAL` sections as a secondary “candidate provision” set.

Do not include `NOT_SUPPORTED` or `INSUFFICIENT_INFORMATION` as positive sections in these overlap metrics. Report zero-denominator cases as N/A, not as fabricated zero performance. Include per-case values and micro/macro aggregates only with clear denominator definitions.

## Disagreement taxonomy

Classify each difference, allowing multiple reasons, as:

1. Provision inclusion/omission (different section set).
2. Statutory element interpretation.
3. Narrative fact interpretation or event sequencing.
4. Missing fact / conditionality / insufficiency.
5. Overlap, alternative provision, or severity issue.
6. Section/subsection or title transcription.
7. Confidence or rationale difference without label difference.
8. Process contamination or packet/reference mismatch.

Record the case and section identifiers only in the restricted comparison artifact. Do not include source identities or source-reported provisions.

## Adjudication and reporting

After independent metrics are locked, a separate qualified adjudicator reviews disagreements with both submissions preserved. Report the number/type of disagreements, adjudicator decisions, rationale, unresolved issues, and any change to final adjudicated labels. Adjudication must never replace or edit either original submission. Distinguish independent agreement from adjudicated outcome in every artifact.

## Eight-case limitations

With only eight cases, one case changes case-level proportions by 12.5 percentage points. Section counts may be small, categories sparse, and cases are selected rather than a representative sample. Kappa can be unstable under prevalence imbalance, exact-set results are sensitive to one extra section, and pairwise F1 measures overlap rather than correctness. Do not claim statistical generalisability, robust legal validity, or benchmark performance from this pilot. Use the pilot to assess process feasibility and identify codebook revisions; expand only with independently reviewed cases and a locked design.
