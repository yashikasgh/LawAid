# Step 2F — Final Recommendations

## Outcome: NOT VERIFIED

The India Code consolidated PDF is identified on its face as the BNS, Act 45 of 2023, as on 6 October 2025. The row-level comparison reports 356 `FORMATTING_ONLY_DIFFERENCE` rows, one `EXTRA_LOCAL_TEXT` row (section 358; its statutory body matches but local text appends the Statement of Objects and Reasons), and one `UNRESOLVED` row (section 146). Thus 357 statutory bodies matched after the stated normalization, and section 146 remains unverified. Titles and chapter assignments are reported as matching across all 358 rows. Do not claim an all-358 text match.

The original Gazette PDF identity is verified, but its two-column marginal-heading layout makes text extraction unreliable. Only a representative page was visually reviewed; all 358 Gazette section comparisons remain unresolved. Later central/state amendment and §106(2) commencement questions also remain unresolved. Therefore this is not legal verification through 30 December 2026 and must not be described as a verified current statutory baseline.

## Penalty and punishment fields

- Parser-derived `penalty`: 56 stored/replay matches, 302 blank-stored/non-empty-replay differences. Git establishes that commit `5756ff0` blanked the prior 302 values. The current extraction is a broad last-one-or-two-keyword heuristic; 62 of its strings lack a punishment-formula phrase and 36 sections have more than two regex matches. Do not restore the values automatically. The field is absent from retrieval document construction.
- Retrieval-visible `punishment`: 287 enriched fields match the local Schedule I parser output exactly; 71 are blank with no local Schedule I row. This proves local data correspondence, not legal adequacy. The BNSS Schedule I text itself disclaims that the table is a definition or the BNS-prescribed punishment. All 358 field-level statutory-accuracy labels remain `UNRESOLVED`.

## Before freezing E1–E4

1. Use Policy A (statutory text only) for the primary experiment corpus. Preserve Schedule I values outside primary retrieval text; if compared, run them as a separately versioned secondary condition, consistently for E1–E4.
2. Record the source PDF and corpus checksums, legal as-of date, exact field policy, dataset checksum, and index build metadata in every run artifact.
3. Complete qualified visual review of original Gazette sections or document why the 2025 consolidated copy alone is accepted as the research text source.
4. Resolve central/state enactment and commencement records through 30 Dec 2026, including BNS §106(2). Do not import proposed state changes into the central corpus.
5. Keep corpus/index changes separate and reviewed; this audit changed no data.

## Index and experiment status

Read-only inspection of `lawaid_research_nomic_v1` found 536 records, 358 distinct sections, collection dimension 768, model `nomic-embed-text:latest`, digest `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`. Production ChromaDB was not accessed. E1–E4 were not run.
