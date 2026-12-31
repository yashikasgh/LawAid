# Exploratory E1–E4 results summary

**Classification: exploratory engineering diagnostics only.** `corpus_approval=NOT_APPROVED`; `gold_labels_available=false`; `benchmark_valid=false`; `legal_accuracy_metrics=NOT_COMPUTED`.

Source collection copy: 536 records / 358 unique section IDs. Target copy count: 536. Source logical content hash matched before/after: True.

Query and top-20 completion counts:

| Method | Successful query cases | Top-20 completed | Status |
|---|---:|---:|---|
| E1 | 8/8 | 8/8 | completed |
| E2 | 0/8 | 0/8 | not_run_model_digest_verification_failed |
| E3 | 0/8 | 0/8 | not_run_model_digest_verification_failed |
| E4 | 0/8 | 0/8 | not_run_model_digest_verification_failed |

Model verification status: `unavailable`. No official benchmark metrics were computed. The exact snapshot, run failures, latency and ranking comparison are in adjacent artifacts.

## Descriptive latency and ranking observations

E1 BM25 completed 8/8 single-pass queries. Latency in ms: mean `143.298`, median `145.601`, min `118.217`, max `169.723`. No cold start was isolated. Each E1 output contains 20 section-level results.

E2, E3, and E4 each have 0/8 completed query cases and 0/8 top-20 outputs because exact current Ollama digest verification failed at local model-list connectivity. Cross-method top-5/top-10 overlap is therefore N/A; no winner or legal correctness judgement is made. E3's local deterministic query preparation produced a total of 12 variants over eight cases; these are query text transformations only. E4 candidate-source counts are N/A because retrieval did not start.
