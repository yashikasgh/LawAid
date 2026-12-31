# Step 4G E4 similarity provenance audit

This audit uses the saved `step4f_corrected_e4_20261230T222650903480Z` artifacts. No retrieval, embedding, ablation or relevance metric was run. The official benchmark remains **BLOCKED**.

## Finding

`0.12` is the keyword distance floor, not a measured dense distance. In [retrieve_bns.py](../ai/rag/retrieval/retrieve_bns.py#L126), `_keyword_fallback_search` computes a lexical score and at line 175 assigns `round(max(0.12, 0.45 - score * 0.04), 4)`. The floor is reached for integer scores of at least 9. All 480 saved keyword candidates have distance 0.12.

In [step4f_channels.py](../evaluation/experiments/lawaid_e1_e4/step4f_channels.py#L69), `fuse_channels` preserves those values and calls `rerank_section_candidates`. In [reranker.py](../ai/rag/retrieval/reranker.py#L145), the first candidate initializes `best_distance` and `best_similarity` using its distance and `max(0, 1-distance/2)`. Missing distance defaults to 1.0. Lines 164–166 replace both values whenever any later candidate has a smaller distance, regardless of source. At line 183 the reranker adds 0.1 times that similarity. The Step 4F wrapper at line 101 applies the configured weight to the same similarity and rounds the final weighted score to six decimals.

The arithmetic is correct for the implemented formula. The provenance is incorrect for semantic interpretation. The 158 sections with distance 0.12 have similarity 0.94 and bonus 0.094 derived from a lexical proxy. Of these, 115 have keyword-only sources and 43 also have a dense candidate whose measured distance is larger. The remaining two are dense-only and have measured distances 0.8010745048522949 and 0.8127383589744568, giving transformed values 0.5994627475738525 and 0.5936308205127716. The bonus is applied equally to unrelated keyword-floor candidates.

## Dense comparison and metric

The saved document candidate file contains 60 dense documents per case. Grouping by case and section and taking the minimum dense distance shows that all 43 mixed-source final sections have a saved best distance different from the measured dense minimum. The two dense-only sections agree with their dense distances. The 115 keyword-only sections have no dense candidate in the saved depth-60 pool. This does not establish that no dense distance could be computed for them.

The stored snapshot configuration in `corpus_snapshot_manifest.json` identifies `hnsw.space=l2`. Chroma defines this as squared Euclidean distance in its [collection documentation](https://cookbook.chromadb.dev/core/collections/). For unit vectors, `1 - squared_L2/2` equals cosine similarity. The 536 exported document vectors have norms between 0.9999994115 and 1.0000007025. Query vectors and their norms were not saved, so the unit-query assumption cannot be independently verified for this run. The transform is not a general L2-to-cosine conversion. The dense query path returns Chroma distances at [retrieve_bns.py:364](../ai/rag/retrieval/retrieve_bns.py#L364) and [line 421](../ai/rag/retrieval/retrieve_bns.py#L421).

## Case evidence

The mixed column counts final sections with dense and keyword sources. All mixed sections have their dense distance displaced by the lexical floor. The two dense-only sections are both in PILOT-010. The sensitivity columns compare the saved bonus ranking with weighted RRF alone over the entire saved candidate pool.

| Case | Mixed | Keyword only | Dense only | Original top-20 ranks changed | Shared top 5 | Shared top 10 | Shared top 20 |
|---|---:|---:|---:|---:|---:|---:|---:|
| PILOT-001 | 6 | 14 | 0 | 15 | 5 | 6 | 12 |
| PILOT-002 | 5 | 15 | 0 | 16 | 4 | 6 | 10 |
| PILOT-003 | 10 | 10 | 0 | 13 | 5 | 9 | 14 |
| PILOT-004 | 2 | 18 | 0 | 19 | 2 | 3 | 5 |
| PILOT-006 | 3 | 17 | 0 | 17 | 3 | 4 | 6 |
| PILOT-008 | 8 | 12 | 0 | 13 | 5 | 8 | 10 |
| PILOT-010 | 2 | 16 | 2 | 19 | 2 | 4 | 8 |
| PILOT-011 | 7 | 13 | 0 | 14 | 5 | 7 | 12 |

The score replay reproduced all eight original ordered top-20 lists and all 160 final scores. The sensitivity CSV includes every section in the saved candidate union, its reconstructed original rank and weighted-RRF-only rank. Positive rank change means a lower position without the bonus. It uses full-precision weighted RRF alone and stable candidate insertion order for ties. Original combined scores use six decimal rounding. These are counterfactual rankings within saved candidates, with no fresh retrieval. Rank changes do not establish legal relevance or quality.

Reproduce with `python evaluation/experiments/lawaid_e1_e4/audit_step4g_scores.py` from the repository root. The script writes the Step 4G sensitivity CSV only. It never opens a database or calls a model.

## Canonical title and database path

The channel CSV records seven cases with no extracted terms and one lookup for PILOT-006 with zero results. The exact-title predicate in [step4f_channels.py:42](../evaluation/experiments/lawaid_e1_e4/step4f_channels.py#L42) uses `_extract_offence_keywords` and exact `Term.` title equality. The earlier audit identified `Missing.` for that lookup. Zero matches are consistent with this narrow heuristic. No title candidates entered fusion. This run effectively combined dense and keyword lists.

The run configuration retains the original research path inside `source_config`. Its separate `snapshot` field identifies `C:\\Users\\rajse\\Desktop\\LawAid\\evaluation\\data\\chroma_lawaid_step4_exploratory_v1`, collection `lawaid_step4_exploratory_v1`. [run_step4f_corrected_e4.py:38](../evaluation/experiments/lawaid_e1_e4/run_step4f_corrected_e4.py#L38) calls `base.verify_inputs`, which opens `SNAPSHOT_DB` in [the Step 4C module:94](../evaluation/experiments/lawaid_e1_e4/run_step4c_section_top20.py#L94). The dense call at [line 67](../evaluation/experiments/lawaid_e1_e4/run_step4f_corrected_e4.py#L67) passes that same path and collection to `retrieve_research`, which opens its `db_path` at [research_retrieval.py:29](../evaluation/research_retrieval.py#L29). Title and keyword use the collection returned by verification. This establishes the path from the code and saved configuration. No independent filesystem access trace was recorded.

All Step 4F output hashes match its manifest. No historical artifact was changed. See the correction recommendation before any new retrieval run.
