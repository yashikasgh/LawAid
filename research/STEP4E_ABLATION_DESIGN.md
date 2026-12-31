# Step 4E — Controlled Retrieval Ablation Design

Status: **design only; no ablation executed**. The official benchmark remains **BLOCKED**. This plan uses no gold labels and specifies no accuracy or relevance metrics.

## Fixed experimental inputs

- Corpus: existing isolated collection `lawaid_step4_exploratory_v1`, logical content SHA-256 `eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e` (536 records, 358 sections).
- Queries: the same eight v2 complaint narratives and the existing deterministic `_query_variants` transform. Keep the packet SHA-256 `d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a`.
- Dense embedding: local `nomic-embed-text:latest`, pinned digest `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`, dimension 768. Stop on model mismatch or embedding error; no fallback.
- Candidate depth: use a uniform 60 documents per query list and per channel. If any condition has fewer than 20 unique section IDs in any case, rerun the whole comparison matrix uniformly at 100, then 200, then 536. Record each stage. Never pad.
- Reporting: section IDs are the unit; keep document-level candidate lists and channel labels. Cap final rankings at 20 unique sections per case. No candidate may be filtered using labels or predictions.
- Timing: report per-call and per-case latency descriptively, with cold/warm state declared. Compare section ordering/overlap only as engineering diagnostics.

## Conditions

| ID | Candidate sources | Query count | Section aggregation | Purpose |
|---|---|---:|---|---|
| A | Dense only | 1 | Preserve dense distance order after first-occurrence section dedup | Dense-only baseline. A single-list rank-only RRF control is order-equivalent and may be recorded separately. |
| B | Dense + canonical exact-title candidates | 1 | Apply the same rank-only merge as C/D | Isolate the existing exact metadata title lookup contribution. Explicit numeric-section matches must be logged separately; they are not present in the current narratives. |
| C | Dense + existing keyword candidates | 1 | Apply the same rank-only merge as B/D | Isolate `_keyword_fallback_search` candidates even when dense already fills the pool. This is an ablation harness invocation of the existing search function, not a change to production fallback behavior. |
| D | Dense + canonical exact-title + keyword candidates | 1 | Same rank-only merge as B/C | Measure combined channel contribution under a shared candidate and merge policy. |
| E | Dense, one or more query lists | 1 for the single-query control; use unweighted `sum(1/(60+r_q))`, no similarity bonus | Standard unweighted RRF | Provide a clearly specified textbook rank-fusion baseline. |
| F | Same exact candidate lists as the paired E run | Same as E | Existing diminishing weighted RRF `(1, .5, .25, .125)` plus `0.1 * best_similarity` | Reproduce the active reranker formula, then compare with E while explicitly acknowledging the weight-formula difference. |
| F0 (recommended control) | Same exact candidate lists as F | Same as F | Existing diminishing weighted RRF with similarity component removed | Isolate the similarity bonus itself. The current reranker hardcodes the bonus; a research wrapper must recompute from saved ranks/distances or expose an evaluation-only score option without changing retrieval. |
| G | Dense, original query vs original + existing deterministic variant | 1 vs existing 1–2 variants | Use the same unweighted RRF from E for both arms | Isolate query multiplicity from the current bonus. For single-query RRF, rank order should remain the dense order. |

### Merge and ranking controls for B–D

For every arm, save each channel’s candidate IDs, per-channel rank, section, and score. Use the same section-level rank-only merge rule across B, C, and D (preferably standard unweighted RRF with `k=60`, no bonus) so any ordering change can be attributed to an added candidate source. Give each source a stable query key such as `dense`, `title`, or `keyword`; do not change ranks inside a source. Keep deduplication by document ID within a source and by section ID for the final reporting unit. If a source has no candidates, record zero; do not synthesize one.

This channel-level harness must call the active functions already present in [retrieve_bns.py](../ai/rag/retrieval/retrieve_bns.py): `_extract_offence_keywords`, the same `collection.get(where={"title": ...})` lookup, and `_keyword_fallback_search`. The current hybrid route is not an independent-channel comparison: keyword search only runs when the merged list has fewer than `top_k`, and Step 4C currently does not call RRF for E4. Preserve this limitation in the design log.

## Comparisons to report

1. A versus B, C, and D: section-set and rank changes when exact-title, keyword, or both sources are added under the shared B–D merge.
2. E versus F: textbook unweighted RRF versus the current weighted-plus-bonus formula. This is a formula comparison, not a bonus-only attribution.
3. F0 versus F: effect of the similarity bonus while holding candidate lists and diminishing weights fixed.
4. G single versus multi-query: effect of deterministic query count under the same rank-only RRF. Save per-query candidate rankings and number of unique query variants; do not represent identical variants as additional independent information.
5. For all pairs, publish top-5/top-10/top-20 section-ID overlap and latency only as descriptive system diagnostics. Do not label a section correct or relevant.

## Execution safeguards and unresolved points

- Write to a new timestamped directory; do not alter E1–E4 Step 4C files, manifests, or either ChromaDB collection.
- Verify snapshot hash, model digest, dimension, packet hash, configs, and code revision before each run. Store exact candidate-depth schedule and channel counts.
- The saved Step 4C run has `candidate_sources` only for candidates that survived current hybrid retrieval. It cannot retroactively establish exact/title/keyword attempted-call timings. The planned ablation must log channel attempt status, returned count, unique-section count, merge input count, and final count at execution time.
- Current RRF calls add a hardcoded similarity term and use diminishing weights. The E, F, and F0 formulas above must be labeled separately. Do not call F0 “standard unweighted RRF.”
- The keyword fallback is a scoring/ranking path whose `distance` is a heuristic derived from term counts; it is not a dense distance. Rank-only fusion avoids pretending these channel scores share a calibrated scale.
- No ablation has been run, no ablation output exists, and no relevance-dependent result is available.
