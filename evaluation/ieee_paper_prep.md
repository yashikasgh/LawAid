# IEEE paper preparation: verified results and limitations

## Measurement snapshot

All eight ablations below ran over the existing 30-case pilot with `offline_deterministic_baseline`. The F1 and exact-match columns are outputs of the repository's deterministic evaluator, not live LLM quality estimates. Retrieval metrics are measured only when the saved retrieval backend returned a usable candidate set. The current Chroma collection accepts 768-dimensional vectors; the available fallback embedding path produced 384-dimensional vectors and no local Ollama service was reachable. Therefore dense is N/A and the requested hybrid mode degraded to lexical fallback.

| Run | Retrieval backend observed | Recall@5 / @10 / MRR | Offline baseline F1 / exact match | Latency p50 / p95 (s) | Regex redaction p50 / p95 (ms) | Provider trace |
|---|---|---:|---:|---:|---:|---|
| Dense, first rank | unavailable: index dimension mismatch; no usable candidate set | N/A / N/A / N/A | N/A: empty-context output | 0.330 / 0.370 | 0.084 / 0.098 | N/A, offline |
| Dense, RRF | unavailable: index dimension mismatch; no usable candidate set | N/A / N/A / N/A | N/A: empty-context output | 0.330 / 0.340 | 0.087 / 0.110 | N/A, offline |
| Exact, first rank | exact-section lookup; no explicit section in these incident queries | 0.0000 / 0.0000 / 0.0000 | 0.0000 / 0.0667 | 0.020 / 0.030 | 0.063 / 0.087 | N/A, offline |
| Exact, RRF | exact-section lookup; no explicit section in these incident queries | 0.0000 / 0.0000 / 0.0000 | 0.0000 / 0.0667 | 0.020 / 0.030 | 0.062 / 0.089 | N/A, offline |
| Hybrid, first rank | lexical fallback only; dense unavailable | 0.3222 / 0.4222 / 0.2259 | 0.5818 / 0.4333 | 0.860 / 1.080 | 0.067 / 0.102 | N/A, offline |
| Hybrid, RRF | lexical fallback only; dense unavailable | 0.3222 / 0.4222 / 0.2259 | 0.5818 / 0.4333 | 0.850 / 0.970 | 0.068 / 0.083 | N/A, offline |
| Lexical, first rank | lexical | 0.2778 / 0.3889 / 0.1981 | 0.5769 / 0.4000 | 0.530 / 0.680 | 0.066 / 0.127 | N/A, offline |
| Lexical, RRF | lexical | 0.2778 / 0.3889 / 0.1981 | 0.5769 / 0.4000 | 0.510 / 0.650 | 0.067 / 0.100 | N/A, offline |
| Live hybrid/RRF connectivity check | lexical fallback only; one case | 1.0000 / 1.0000 / 0.2000 (n=1) | N/A: provider analysis failed | 10.520 / 10.520 (n=1) | 2.259 / 2.259 (n=1) | 4 recorded entries; Groq connection errors/cooldown |

These are machine-specific descriptive measurements. The one-case live row is a connectivity diagnostic, not a benchmark result. Name NER was unavailable in this environment, so the listed redaction timings measure deterministic identifier regex work, not NER inference.

## Per-category failure evidence

The saved `hybrid_rrf_offline` artifact is lexical-fallback-only. In its actual retrieval ranks, BNS 126 (wrongful restraint, T14), 318 (cheating, T16), and 309 (robbery, T05) were absent. Each is therefore classified as a retrieval miss in the generated [per-category breakdown](per_category_error_breakdown.md), not as a legal-reasoning failure. Each has zero predicted supported sections, so per-case precision is N/A (no positive prediction); recall is 0 for these one-case categories. The exact prompt context text was not persisted, so the report does not infer a context-window omission. The 30-case pilot has one case per category and does not support category-generalization claims.

## Threats to validity

1. **Pilot size and labels:** the benchmark contains 30 cases with one case per category. The checked-in cases lack two-annotator, independent-review, and adjudication metadata. They are regression cases, not a reviewed sample for population-level legal accuracy claims. Expansion must follow `annotation_guidelines.md` and the blank `annotation_tracking_template.csv`; scored splits remain blocked until the review fields and category counts satisfy validation.
2. **Evaluator mode:** the eight-run ablation suite used `offline_deterministic_baseline`, not a live provider. Its section-classification F1 and exact-match values characterize that deterministic evaluator on this pilot only.
3. **Retrieval parity:** the 768-dimensional Chroma index could not be queried by the available 384-dimensional fallback. Ollama was not reachable, so dense retrieval is unverified and hybrid runs were lexical fallback only. The lexical and exact measurements do not establish dense or hybrid performance.
4. **Live generation:** the configured Groq chain was attempted on one case and returned connection errors; no successful live-generation output was observed. The one-case retrieval and latency values are not model-quality or throughput estimates.
5. **Privacy coverage:** `en_core_web_sm` and a multilingual spaCy model were absent, and model download failed because DNS/network access to GitHub was unavailable. Name-redaction tests used controlled spans. Runtime redaction measurements therefore cover deterministic email/phone/PAN/Aadhaar patterns only; names can pass through when NER mode is `auto` and its model is unavailable.
6. **Failure attribution:** saved candidate ranks and `raw_analysis` sections support retrieval-miss observations. Exact prompt context text is not persisted, so the artifacts cannot reliably separate context construction/windowing from later analysis decisions for retrieved sections.
7. **Integrity and deferred capabilities:** PDF checks compare raw bytes with SHA-256. They are not canonicalized and are not PKI signatures; approvals remain `APPROVED_UNSIGNED` / `NOT_APPLIED`. Backend audio-file transcription remains HTTP 501, and no cross-encoder reranker is active.
8. **Operational measurements:** latency and redaction percentiles are from this local environment and include unavailable-service behavior. The live row has one sample. SMTP was not configured; fake-transport tests verify wiring, not delivery to a real staging mailbox.

## Source artifacts

- Offline ablation reports and per-case predictions: `evaluation/ablations/*_offline/`.
- Live connectivity diagnostic: `evaluation/live_runs/hybrid_rrf_live/`.
- Category failure audit: `evaluation/per_category_error_breakdown.csv` and `.md`.
- Dataset process: `evaluation/annotation_guidelines.md`, `evaluation/annotation_tracking_template.csv`, and `evaluation/dataset_tools.py`.
