# LawAid retrieval ablation plan

**Status: TECHNICALLY PREPARED; execution BLOCKED.** Freeze this plan only after approved statutory corpus and human-adjudicated labels exist. Never treat the checked-in offline deterministic outputs or illustrative smoke runs as evidence for this plan.

## Experimental unit and gate

Use the same frozen complaint-time query set, approved statutory-only collection, adjudicated section IDs, relevance policy, preprocessing, and top-k for every method. Primary relevance should be sections adjudicated **SUPPORTED**. Treat **CONDITIONAL** as a separately reported sensitivity set only if the legal annotation protocol approves that rule; do not count it as primary relevance by default. **NOT_SUPPORTED** is not relevant; **INSUFFICIENT_INFORMATION** contributes no positive section label. Have the qualified legal reviewer approve this policy before execution. Report Recall@5/10/20, MRR, and nDCG@10 per query and macro aggregate. Preserve raw rankings.

## Source-verified components

The active E1–E4 research configs point to `evaluation/data/chroma_lawaid_research_nomic_v1`, which contains 536 indexed documents across 358 sections and was sourced through enriched documents whose derivation is not established. Therefore the current configs are preparation/testing configurations, not a frozen approved-corpus experiment. A new isolated collection is required after legal approval; never rebuild or alter the existing production or research collections.

The source implements: E1 document-level BM25 (`k1=1.5`, `b=0.75`, regex tokenization); E2 one sanitized dense query; E3 deterministic original-plus-rule-based-offence query variants; E4 hybrid exact/title heuristics, dense retrieval, and conditional keyword fallback. Section RRF groups by section/query and sums up to four unique query contributions weighted `1, 0.5, 0.25, 0.125`, with `k=60`, then adds `0.1 × best_similarity`. E3/E4 configs set this bonus to `0.1`; the no-bonus config cancels it in the runner. This is a project-specific weighted RRF variant, not a plain standard RRF implementation. No active cross-encoder exists.

## Controlled comparisons

| Comparison | Fixed components | Changed component | Existing config / caveat |
|---|---|---|---|
| BM25 vs dense | Same approved corpus, case/query set, IDs, cutoffs, preprocessing | Sparse BM25 vs single-query dense | E1 vs E2. E1 uses stored document text; dense returns section candidates from chunks. Document boundaries/section collapse must be recorded. |
| Single vs deterministic multi-query | Dense model, corpus, cutoffs, RRF and bonus | Query variant count/transform | E2 vs an E3-derived config with a single query while retaining identical fusion settings. `a2_original_query_only.json` must be audited before use; current E2 differs in fusion too. |
| RRF on/off | Same multi-query candidate lists, candidate limit, model, corpus | Fusion on vs first-seen/defined baseline order | E3 vs `a3_rrf_off.json`; note a “first-seen” ordering is not an independent relevance ranker. Freeze tie handling. |
| Bonus on/off | Same candidates and weighted RRF | Similarity bonus 0.1 vs 0 | E3 vs `e3_multiquery_rrf_no_bonus.json` / `a4_rrf_no_similarity_bonus.json`; code explicitly removes the built-in 0.1 before applying configured weight. Verify config equality/hash at run time. |
| Dense vs hybrid | Same approved corpus, query set, cutoffs, Nomic model | Exact/title/keyword hybrid path added | E2 vs E4 is a bundle comparison. It cannot identify the contribution of individual hybrid components. |
| Exact-title contribution | Same hybrid candidates/query | Exact/title heuristics enabled vs disabled | No verified, isolated exact/title-off config was identified. Add and test one only after configuration freeze. |
| Keyword fallback contribution | Same hybrid candidates/query | Conditional keyword fallback on/off | Fallback is in the active retrieval function; no verified controlled off config identified. Add and test one only after configuration freeze. |
| Cross-encoder | Not applicable | N/A | Exclude: no active cross-encoder implementation. E5 config alone does not make it implemented. |

Change one independent variable at a time wherever the code permits. For multi-component E4, label the result “hybrid bundle” rather than attributing gains to one heuristic. Save candidate ranks before and after fusion so the added components can be distinguished.

## Run order after gates

1. Pin approved corpus checksum, section registry, parser/code commit, model tag and digest; build a **new** isolated experiment collection.
2. Freeze de-identified, approved query file and adjudicated label file hashes; confirm no source or label fields enter retrieval inputs.
3. Freeze config hashes and metric/relevance policy; run preflight.
4. Run E1–E4 on the same approved cases and corpus; preserve raw per-case ranks.
5. Run the controlled ablations above on the same cases, changing one variable per run.
6. Compute paired descriptive differences. With eight cases, describe the results as an exploratory pilot; no claim of population generality or superiority. Do not use significance language without a justified, pre-registered analysis and adequate sample.

## Error analysis schema

For each adjudicated miss or rank issue, record case ID, adjudicated relevant section, method/run ID, retrieved rank or absent status, logged candidate provenance, and an evidence-based category: not retrieved; low rank; lexical mismatch; semantic mismatch; query expansion failure; fusion/rank issue; related but distinct provision; or insufficient/ambiguous narrative. Add a causal explanation only when the saved trace supports it. No current benchmark error rows can be filled because no adjudicated labels exist.

## Current result status

The latest E2/E3/E4 files in `evaluation/results/` use a single `SMOKE-ILLUSTRATIVE-ONLY` fixture with empty gold sections and status `N/A_no_adjudicated_gold`. They are smoke artifacts only. Existing `_offline` ablation directories use `offline_deterministic_baseline`, and the old hybrid mode was lexical fallback when dense was unavailable. Keep these separate from the future benchmark results directory.
