# Verified run summary for paper preparation

These are infrastructure verification outputs, not benchmark results. The new development JSONL is empty and no adjudicated research labels exist, so retrieval and recommendation quality remain unmeasured.

| Run / measure | Cases | Result | Scope |
|---|---:|---|---|
| E2 dense retrieval harness | 0 | Recall@5/10/20, MRR, nDCG@10 = N/A; p50/p95 = N/A | Empty development dataset; no retrieval query issued |
| Synthetic privacy smoke evaluation | 3 fixtures | Precision 1.00, recall 1.00, F1 1.00; leakage 0/6 expected identifier instances; false redactions 0 | Deterministic identifier regex only; names excluded, synthetic fixtures only |
| Live provider | 0 | N/A; no provider calls made | No external API request |
| Chroma collection inspection | 536 entries | Stored sample vector dimension 768 | Metadata/index inspection only; Ollama endpoint was not reachable |
| Cross-encoder E5 | 0 | Blocked | No active cross-encoder implementation |

The privacy figures describe only these three controlled fixtures. They are not evidence of general PII recall, name-redaction quality, OCR robustness, multilingual coverage, or performance on real complaints. No classification score or legal correctness claim is made.

Artifacts: `evaluation/results/privacy_synthetic.json`, the latest E2 JSON/CSV in `evaluation/results/`, and `evaluation/experiment_tracker.csv` / `.json`.

## Threats to validity

- No newly collected, independently adjudicated dataset is present. The existing 30-case pilot is not an independent holdout and was not used in this run.
- Dense retrieval could not be exercised because the local Ollama service on port 11434 was unreachable. The stored Chroma vectors are 768-dimensional, but the active embedding model's output dimension/parity could not be checked at runtime.
- The synthetic privacy set is tiny and format-controlled; it omits probabilistic person-name assessment because `en_core_web_sm` is absent in this venv. OCR noise is represented by a narrow Hindi-digit fixture, not actual scanned images.
- No cloud provider, SMTP delivery, or external legal review was exercised. Production latency and failover rates are therefore unknown.
- Existing hybrid retrieval contains exact-section and canonical-title heuristics, and current RRF adds a similarity bonus. Results from that path cannot be interpreted as a pure BM25+dense comparison.
