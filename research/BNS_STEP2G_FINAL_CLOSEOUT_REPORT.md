# Step 2G — Final Corpus Closeout

**Decision: C — NOT READY FOR CORPUS FREEZE.**

The targeted Section 146 issue is resolved: the automated Gazette comparison had not separated the following Chapter VII heading from the section body; the section title and body match the inspected Gazette page 47 and India Code page 59. Section 358 is also resolved at the boundary: subsections (1)–(4) are statutory text; the following Statement of Objects and Reasons begins after the section on India Code PDF page 112. The Gazette prints the “45 of 1860” locator in the margin; it is kept separately in the candidate.

The source scan found all 358 Gazette section anchors. Its body comparison produced **299 exact matches after stated normalization, 39 punctuation differences, 19 unresolved body differences, and 1 additional targeted visual body match for section 358**. The 19 unresolved sections were excluded from the candidate. Gazette marginal heading text matched 353 rows automatically; five headings (sections 146, 174, 175, 315, and 358) were confirmed on rendered pages. These results are screening evidence, not full legal verification.

Individual visual inspection was limited to original Gazette PDF pages 1 (identity, earlier review), 47, 51, 84, and 102. The remaining Gazette pages were not individually reviewed visually. India Code pages 59, 110, 111, and 112 were rendered for the two targeted issues. The row-level status, locator, and visual limits are in `BNS_STEP2G_GAZETTE_VISUAL_REVIEW.csv`.

The separate statutory-only candidate was generated at `evaluation/data/bns_statutory_only_candidate/bns_statutory_only_candidate.jsonl`: **339 records**, SHA-256 `5cf89033a2ec0d2d02148ed62f0b7803a377e440d5559bc9334331330ba8eefb`. It excludes 19 unresolved sections. It has 339 source-comparison-qualified records and **0 qualified legal-review approvals**. Two independently generated JSONL outputs were byte-identical. Candidate build details and hashes are recorded in `BNS_STEP2G_CORPUS_CANDIDATE_MANIFEST.json`.

The 2025 India Code consolidated PDF is the candidate's dated statutory edition. The 2026 amendment/commencement chain is incomplete, so the candidate must not be represented as the full law in force on 30 December 2026. Identified BNS-specific central bills are proposals at the introduced stage or have unresolved later disposition. Tamil Nadu, Maharashtra, and West Bengal leads remain state-specific/unresolved and are not incorporated into the central candidate.

The current E1–E4 configs still target the existing research Chroma collection built from enriched `documents.json`. They do not use this candidate. E1 operates on stored text with BM25; E2 dense; E3 multi-query dense plus RRF and similarity bonus; E4 exact/title/keyword plus dense and RRF. No config was changed and no E1–E4 experiment was run.

The `penalty` replay finding remains 56 matches and 302 blank-stored/non-empty-replay differences; values were not restored. The 287 `punishment` entries remain exact local Schedule I parser correspondences, not verified BNS statutory penalty text. Both enrichment categories are excluded from the candidate.

## Outstanding blockers

- Nineteen original-Gazette body comparisons remain unresolved and excluded.
- Remaining Gazette pages were not individually visually inspected; a qualified reviewer should assess unresolved rows and any layout-sensitive ones.
- Amendment, state assent, and section 106(2) commencement status through the cutoff remain incomplete.
- No qualified legal corpus approval has been obtained.
- Qualified annotators and a separate adjudicator are unconfirmed; privacy-custodian and institutional approval remain pending; controlled reviewer access is not approved; original FIRs were not separately obtained; case-specific legal/privacy questions remain for human review. External annotation remains **HOLD**.
- The new candidate is not embedded or wired to E1–E4. No embeddings or indexes were rebuilt.

No production or research Chroma collection, source PDF, existing corpus JSON, annotation packet, or gold label was changed. No commit or push was made.
