# LawAid BNS retrieval benchmark dataset card

## Current state

The pilot intake contains 15 source-backed candidate records: 11 provisional cases prepared as blinded annotation packets and 4 held/special-review cases excluded from those packets. The 11 candidates have no gold labels, no completed reviewer submissions, no adjudications, and no development/test split. This is an annotation pilot, not a completed benchmark.

## Intended use

After legal annotation and adjudication, the dataset may support retrieval research over a fixed BNS corpus. It is not designed to decide guilt, replace legal advice, or serve as an operational police/legal decision system.

## Sources, transformations, and privacy

Source titles, URLs, locators, court/proceeding details, source-derived facts, source-reported statutory mentions, and hold reasons are preserved in the internal source mapping. Candidate narratives are anonymized paraphrases prepared from the intake’s court-summary facts. The source metadata was not independently fetched or authenticated during this preparation. Unusual event details or monetary amounts may still permit re-identification; legal/privacy review is required before external packet distribution.

## Annotation and splits

Two independent, legally qualified reviewers receive separate identical packets without source mappings, source section mentions, or E1–E4 outputs. Each must explain every proposed BNS provision and record missing facts and uncertainty. A qualified legal adjudicator confirms final labels or resolves disagreements while retaining both submissions. No split is assigned; the eventual plan is 45 development and 155 locked test cases, grouped by source case/family.

## Limitations

The 4 held/special cases need additional legal, source, ethics, or privacy review. The source corpus itself has internal index consistency but unresolved independent official-text verification, as documented in `BNS_SOURCE_PROVENANCE.md`. The 11 provisional narratives are not legal ground truth.
