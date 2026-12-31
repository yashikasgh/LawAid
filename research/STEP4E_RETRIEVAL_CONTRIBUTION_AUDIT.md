# Step 4E — E3/E4 Retrieval Contribution Audit

## Scope and evidence

This is a read-only audit of the completed exploratory run `step4c_section_top20_20261230T204547990351Z`. It reads the Step 4C JSONL/CSV files, its manifest, the prior Step 4B `query_variants.jsonl`, the E2/E3/E4 configs, and the active retrieval/fusion source. It does not access production or the original research ChromaDB, annotations, AI preliminary annotations, or gold labels. No retrieval or ablation was run.

The Step 4C manifest pins the isolated snapshot logical SHA-256 to `eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e`, model `nomic-embed-text:latest`, digest `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`, dimension 768, and candidate depth 60. All 8 cases have 20 final unique section IDs for each E1–E4 method.

## E4 execution path and actual contributions

The Step 4C runner calls `retrieve_research(... retrieval_mode=config["retrieval_method"], top_k=depth ...)` at [run_step4c_section_top20.py:148–165](../evaluation/experiments/lawaid_e1_e4/run_step4c_section_top20.py). `retrieve_research` validates collection identity, stored model identifier/digest/dimension, then calls the existing `retrieve_bns.retrieve` with strict local Ollama embeddings at [research_retrieval.py:12–61](../evaluation/research_retrieval.py).

For `retrieval_mode="hybrid"`, `retrieve_bns.retrieve` can perform these steps:

1. **Explicit-section metadata lookup.** `_extract_explicit_section_numbers` and `collection.get(where={"section": sec_num})` ([retrieve_bns.py:35–79, 197–299](../ai/rag/retrieval/retrieve_bns.py)).
2. **Canonical offence-title lookup.** `_extract_offence_keywords` then exact metadata equality against a generated title such as `Theft.` ([retrieve_bns.py:82–124, 302–337](../ai/rag/retrieval/retrieve_bns.py)). This is a narrow root-title lookup, not general fuzzy title matching.
3. **Dense vector retrieval.** The explicit Ollama query embedding is checked for dimension, then passed to Chroma `collection.query` with `n_results=top_k` ([retrieve_bns.py:339–429](../ai/rag/retrieval/retrieve_bns.py)).
4. **Keyword fallback.** `_keyword_fallback_search` is called only when hybrid’s merged pre-return list is shorter than `top_k` ([retrieve_bns.py:126–194, 436–450](../ai/rag/retrieval/retrieve_bns.py)).
5. Document IDs are deduplicated using `seen_ids`; ranks are reassigned in the merged order and results are sliced to `top_k` ([retrieve_bns.py:258–267, 340–345, 400–430, 452–459](../ai/rag/retrieval/retrieve_bns.py)).
6. Step 4C then collapses candidate documents to the first occurrence of each section and keeps 20 ([run_step4c_section_top20.py:172–205](../evaluation/experiments/lawaid_e1_e4/run_step4c_section_top20.py)).

### Saved E4 channel evidence, case by case

`document_level_rankings.jsonl` contains 60 E4 candidates per case, all tagged `semantic_vector_search`. The unique-section count below is the number represented in those 60 documents before the final top-20 cutoff. Exact-section, canonical-title, and keyword counts are returned candidates, not merely possible code paths.

| Case | Explicit-section candidates | Canonical-title candidates | Dense candidates / unique sections | Keyword-fallback candidates | Candidates entering RRF | Unique sections after section dedup | Final top 20 |
|---|---:|---:|---:|---:|---:|---:|---:|
| PILOT-001 | 0 | 0 | 60 / 35 | 0 | 0 | 35 | 20 |
| PILOT-002 | 0 | 0 | 60 / 39 | 0 | 0 | 39 | 20 |
| PILOT-003 | 0 | 0 | 60 / 52 | 0 | 0 | 52 | 20 |
| PILOT-004 | 0 | 0 | 60 / 29 | 0 | 0 | 29 | 20 |
| PILOT-006 | 0 | 0 | 60 / 50 | 0 | 0 | 50 | 20 |
| PILOT-008 | 0 | 0 | 60 / 44 | 0 | 0 | 44 | 20 |
| PILOT-010 | 0 | 0 | 60 / 44 | 0 | 0 | 44 | 20 |
| PILOT-011 | 0 | 0 | 60 / 41 | 0 | 0 | 41 | 20 |

For PILOT-006, the current offence-term extractor returns the term `missing`, so the canonical-title lookup path is attempted with the exact title value `Missing.`; it returns no document candidate. The other seven narratives yield no explicit section number or canonical offence term under these extractors. The E4 saved candidates confirm no exact/title candidate was inserted. In all eight calls the 60 dense results meet `top_k=60`, so the conditional keyword fallback is not entered. No lexical/title candidate influenced the final ranking.

There is no Step 4C field saying “RRF ran” per case. The source is decisive: only `if method == "E3"` calls `rerank_section_candidates`; E4 takes the `else` first-occurrence section dedup path at [run_step4c_section_top20.py:172–180](../evaluation/experiments/lawaid_e1_e4/run_step4c_section_top20.py). Therefore E4 had **zero candidates entering fusion** and used **no RRF or similarity bonus**, despite E4 config declaring `reranking_method="rrf"`, `rrf_k=60`, and `similarity_bonus_weight=0.1` in [e4_hybrid_rrf.json](../evaluation/configs/e4_hybrid_rrf.json).

### Why E4 equals E2

The saved E2 and E4 document-level lists match per case across all 480 records: document ID, rank, and distance are identical. E4’s returned candidate source is dense-only in all cases. The Step 4C section aggregator preserves the first candidate per section for E2 and E4, with the same input order. Consequently all 160 ordered section IDs and their distance scores are identical. The cause is established by both artifact equality and the runner branch; it is not evidence that exact-title or keyword retrieval improved or agreed with dense retrieval.

## E3 query and fusion audit

The Step 4C runner creates E3 variants with the existing `_query_variants(clean, 2, True)` function and executes each returned variant at the same depth ([run_step4c_section_top20.py:148–169](../evaluation/experiments/lawaid_e1_e4/run_step4c_section_top20.py)). `_query_variants` returns the sanitized original query and, when controlled offence phrases match, one deterministic offence-term query ([run_research_experiment.py:69–82](../evaluation/run_research_experiment.py); phrase inventory: [ner_extractor.py:12–40](../ai/rag/ner/ner_extractor.py)). No LLM generates variants.

| Case | Retrieval / query-embedding calls | Distinct variant-2 present | Final sections with 2 query occurrences | E2/E3 ordered section IDs identical? | Top-20 intersection |
|---|---:|---|---:|---|---:|
| PILOT-001 | 1 | No | 0 | Yes | 20 |
| PILOT-002 | 2 | Yes | 1 | No | 15 |
| PILOT-003 | 1 | No | 0 | Yes | 20 |
| PILOT-004 | 2 | Yes | 14 | No | 15 |
| PILOT-006 | 1 | No | 0 | Yes | 20 |
| PILOT-008 | 1 | No | 0 | Yes | 20 |
| PILOT-010 | 2 | Yes | 18 | No | 14 |
| PILOT-011 | 2 | Yes | 16 | No | 15 |

Each successful `retrieve_research` call takes one query through the pinned Ollama embedding path; the saved E3 candidate rows contain 60 results for each call. The four second variants are deterministic short offence-term strings: `theft` for PILOT-002, `assault criminal intimidation` for PILOT-004 and PILOT-011, and `assault` for PILOT-010. The other four cases ran only the original query. The single-query cases preserve E2’s ordered section IDs; the four distinct second-query cases change the fused ordering. Their top-20 set intersections are 15, 15, 14, and 15 sections respectively; the mean top-20 Jaccard overlap across all eight cases is 0.792 (descriptive ranking overlap only). The run is not a gold-label or correctness comparison. E3 scores differ from E2’s raw distances even on the four identical-order cases because E3 applies its RRF-plus-bonus score.

## Score calculation verification

- **E2:** section ordering is the original dense candidate order after first-occurrence section deduplication. The saved `original_retrieval_score` is the dense `distance` (lower-ranked distance order), not a cosine similarity. E4 uses the same distance field and order.
- **E3:** the saved section score is the output of the actual `rerank_section_candidates` implementation. Across all 160 E3 section records, recomputation from saved per-query document ranks and distances matched the saved six-decimal scores with zero mismatches.
- The implementation is a **diminishing weighted multi-query RRF plus a similarity bonus**, not textbook unweighted RRF. For section (s), it uses the best rank per unique query, `rrf_k=60`, weights `(1, 0.5, 0.25, 0.125)` on the best four reciprocal-rank terms, and `0.1 * best_similarity`; see [reranker.py:103–200](../ai/rag/retrieval/reranker.py). `best_similarity = max(0, 1 - distance/2)` is computed at [reranker.py:130–145](../ai/rag/retrieval/reranker.py). The saved score is `round(weighted_rrf + 0.1 * best_similarity, 6)`.
- The bonus is a distance transform used as a similarity-like value. The saved collection configuration says `hnsw.space="l2"`; this is not a separately verified cosine similarity.
- **E4:** no RRF score is present or computed in the Step 4C execution branch. E4’s configured RRF and bonus settings are unused by that runner. Its saved `original_retrieval_score` is the dense distance of the first candidate occurrence retained for each section.

## Findings and unresolved questions

1. Step 4C’s E4 result is not a hybrid contribution experiment: its saved candidate stream is dense-only for all eight cases.
2. The E4 config and Step 4C implementation disagree about RRF. The config says RRF/bonus; the runner skips fusion for E4. This audit does not change either.
3. The active hybrid’s keyword path is fallback-only. At depth 60, a full dense result list prevents it from contributing. A separate keyword ablation must call the existing keyword search independently if its contribution is to be measured.
4. Step 4C retained per-document channel tags, but did not persist explicit/title/keyword attempted flags or per-channel zero-result diagnostics. Zero returned candidates are supported by saved source tags plus the current query predicates and code path; exact query timing/return counts were not logged as individual diagnostics.
5. E3 query variants are preserved in [`step4b_20261230T202830007972Z/query_variants.jsonl`](../evaluation/results/lawaid_e1_e4_exploratory/step4b_20261230T202830007972Z/query_variants.jsonl); the Step 4C document records preserve `variant-1`/`variant-2` IDs and candidates, but not query text or a per-variant hash in the Step 4C manifest.

No results, source code, manifest, model, snapshot, or packets were modified by this audit. Accuracy and relevance metrics were not calculated. Official benchmark status remains **BLOCKED**.
