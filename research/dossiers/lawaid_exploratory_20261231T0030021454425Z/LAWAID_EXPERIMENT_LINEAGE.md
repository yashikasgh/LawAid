# LawAid experiment lineage

## Saved runs

All paths below are relative to
`evaluation/results/lawaid_e1_e4_exploratory/`. Each manifest's listed output
hashes were checked against the files during dossier preparation. This verifies
file consistency with the manifests, not independent legal correctness or
execution provenance.

| Run directory | Manifest SHA-256 |
|---|---|
| `step4c_section_top20_20261230T204547990351Z` | `d21b8af31fd5b1bebd2ba3b7ba3b2a15cd310ca1331e93c51b159cc3058ff5e2` |
| `step4f_corrected_e4_20261230T222650903480Z` | `4d37808fba7cb3f38db86c7999d4c041fdcf75a5d166dbd00703d83f8a3a753e` |
| `step4h_corrected_e4_20261230T234523872873Z` | `2ed1f366829fbca14b93a4038e7506c0a033254efbb23ba09e17e10289a4e717` |
| `step4i_scoring_ablation_20261231T000201596580Z` | `c3caa58522e5be7b7df2d5fd32a1aa441c905014fc87ca81544e63f0e3037345` |
| `step4j_bonus_sensitivity_20261231T000958003607Z` | `0cf7f1d129438e3fcd250b3e3111902ba4d66366277289373e609ab24d81c172` |

The manifest files are `experiment_manifest.json`, `e4_manifest.json`,
`e4_manifest.json`, `ablation_manifest.json` and `sensitivity_manifest.json`
respectively. Step 4C recovered its summary after a summary-generation failure
without rerunning retrieval. It reused E1. Its selected candidate depth was 60.

## Configuration and implementation

Current source inspection provides the following implementation references.
Run manifests identify saved inputs and outputs. A current file hash alone
does not establish that the identical source revision executed historically.

| Source | Behavior |
|---|---|
| `evaluation/run_research_experiment.py` | `_tokens`, `_bm25`, `_query_variants` |
| `evaluation/experiments/lawaid_e1_e4/run_step4c_section_top20.py` | `method_stage`, section collapse, E3 fusion, snapshot override |
| `evaluation/research_retrieval.py` | `retrieve_research`, model and digest checks |
| `ai/rag/retrieval/retrieve_bns.py` | Dense, title and keyword paths, `_keyword_fallback_search` |
| `ai/rag/retrieval/reranker.py` | `rerank_section_candidates`, diminishing rank weights |
| `evaluation/experiments/lawaid_e1_e4/step4f_channels.py` | Explicit channel collection and historical mixed-source fusion |
| `evaluation/experiments/lawaid_e1_e4/step4h_scores.py` | `fuse_source_aware`, measured dense distances only |
| `evaluation/experiments/lawaid_e1_e4/run_step4h_corrected_e4.py` | Isolated E4 runner and provenance checks |
| `evaluation/experiments/lawaid_e1_e4/run_step4i_scoring_ablation.py` | Fixed-candidate scoring replay |
| `evaluation/experiments/lawaid_e1_e4/run_step4j_bonus_sensitivity.py` | Bonus-weight replay and independent component checks |

The template files are `evaluation/configs/e1_bm25.json`,
`e2_dense.json`, `e3_multiquery_rrf.json` and `e4_hybrid_rrf.json` in
the same directory. E2–E4 require Ollama embeddings, dimension 768. E3
sets query variants to 2, RRF k to 60 and bonus weight to 0.1. E4 sets
one query variant and the same k and bonus. E1 has no embedding model.
Generation is disabled and the LLM model is null in these templates.
The Step 4H `e4_configuration.json` records the effective snapshot,
depth 60, rank origin 1, squared L2, bonus 0.1 and source config SHA-256
`3eb31e332b86ccdcd0efb85785a51169dbef8ef74d64ada57a2fc22ddc84c622`.

## Scoring details

- BM25 uses document frequency over stored documents, unique query tokens,
  IDF log(1 + (N − df + 0.5)/(df + 0.5)), k1=1.5 and b=0.75.
  Tokens match Unicode word characters after lowercasing. Each section keeps
  its highest-scoring document.
- E3 uses a fixed controlled-offence expression list to add at most one
  offence-term query. Four cases used one query and four used two. The shared
  section reranker keeps the best rank per query before applying the
  diminishing weights and the 0.1 similarity bonus.
- The canonical-title path uses exact metadata equality with a generated
  `Term.` string. It produced no candidates in 4H. The keyword helper scores
  whole-word title matches by 10, title substrings by 4 when no whole-word
  title match occurs, and full searchable-text occurrences by 2 each. Its
  synthetic distance is max(0.12, 0.45 − 0.04 × score), rounded to four
  decimals. This distance is lexical metadata and is never a dense measurement.
- Step 4I B sums reciprocal ranks with equal weights. C uses descending
  rank-ordered weights. D adds the dense-only bonus. Step 4J holds C's
  full-precision weighted RRF constant and changes only the bonus weight.
  Final scores are rounded to six decimals before stable sorting.
- Jaccard is the intersection size divided by union size of the two top-k
  section sets. Reported means and medians aggregate per-case values.
  Step 4J Kendall τ compares ordinal ranks on shared top-20 IDs only.

## Score-provenance correction

Step 4F is **E4_SCORE_PROVENANCE_INVALID_SUPERSEDED** and is retained only
for audit history. Its section reranker took the minimum distance across
channels. The keyword helper's distance floor of 0.12 produced an apparent
similarity of 0.94 and a bonus of 0.094. In the saved final 160 results,
158 used that floor, comprising 115 keyword-only and 43 mixed-source
sections. The other two were dense-only. Those lexical proxies cannot be
interpreted as measured semantic similarities.

Step 4H preserves channel ranks and uses only measured dense distance for
the semantic bonus. Missing dense measurements produce null similarity and
zero bonus. Its manifest records unit-norm checks for documents and queries.
All 505 section-level provenance checks passed. The title channel contributed
zero candidates. Step 4H final lists contain 120 dense-only and 40 mixed
sections across cases.

The saved 4F and 4H dense candidate lists differ in ordered IDs or ranks.
Both contain 480 dense rows. Their keyword lists have identical ordered IDs
and distances. Consequently a direct 4F–4H ranking difference is not an
isolated estimate of the scoring correction. Steps 4I and 4J provide fixed-pool
comparisons using the 4H candidates.

## Replay lineage

Step 4I A reused 4C E2; B, C and D used identical 4H dense and keyword
candidate lists. Their per-case candidate hashes matched. D reproduced
the 4H top-20 rankings and scores. Step 4J reused those same lists and
fixed weighted RRF while varying only the dense bonus across 0, 0.025,
0.05, 0.075, 0.1, 0.15 and 0.2. Weight 0 reproduced C and weight 0.1
reproduced D and 4H. Both are offline scoring replays with no new retrieval.

The two v2 packet files share SHA-256
`d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a`,
as recorded in 4C and 4H. The pilot IDs are PILOT-001, 002, 003, 004, 006,
008, 010 and 011. No narratives or source identities are reproduced here.
