# LawAid AI Legal Accuracy Evaluation Report

**Total Benchmark Cases**: 1
**Evaluation Mode(s)**: live
**Evaluation Methodology**: BNS RAG evaluation over 1 cases; generation mode is reported above. Retrieval metrics use measured candidate ranks; 0 cases were marked N/A because their retrieval backend was unavailable.

**Retrieval backend statuses**: lexical_fallback_only=1

**Generation limitation**: 1/1 cases did not complete legal analysis; section-classification metrics include unavailable-provider output and are not a valid generation-quality estimate.

## 1. Executive Summary Metrics

| Metric | Value |
| :--- | :---: |
| **True Positives (TP)** | 0 |
| **False Positives (FP)** | 0 |
| **False Negatives (FN)** | 1 |
| **Precision (Micro)** | 0.0000 (0.00%) |
| **Recall (Micro)** | 0.0000 (0.00%) |
| **F1 Score (Micro)** | 0.0000 (0.00%) |
| **Exact-Match Accuracy** | 0.0000 (0.00%) [0/1] |
| **Retrieval Recall@5 (macro)** | 1.0000 (100.00%) |
| **Retrieval Recall@10 (macro)** | 1.0000 (100.00%) |
| **Retrieval MRR (macro)** | 0.2000 |
| **End-to-end latency p50 / p95 (s)** | 10.520 / 10.520 |
| **PII redaction cost p50 / p95 (ms)** | 2.259 / 2.259 |
| **Provider failures / cooldown skips** | 2 / 2 |
| **False-Positive Rate** | 0.0000 (0.00%) |
| **False-Negative Rate** | 1.0000 (100.00%) |
| **Uncertainty F1 Score** | 0.0000 (0.00%) |

## 2. Category Performance Breakdown

| Category | Total Cases | Exact Matches | Precision | Recall | F1 Score |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Simple theft | 1 | 0 | 0.0% | 0.0% | **0.0%** |

### Per-category failure counts

| Category | Supported FN | FP | Uncertainty FN | Retrieval misses among supported FN |
| :--- | ---: | ---: | ---: | ---: |
| Simple theft | 1 | 0 | 0 | 0 |

## 3. Error & Failure Diagnostic Analysis

- **Retrieval Failures**: 0 measured instances (expected section not present in candidate pool).
- **Generation/Evaluator Failures**: 1 measured instances (section was retrieved but omitted from supported predictions).
  - Case T01 (Simple theft): Section 303 was retrieved but not marked supported.
- **Missing-Fact Handling Failures**: 0 instances.

## 4. Evaluation Interpretation

These metrics describe the saved prediction artifact in mode(s): `live`. They are descriptive pilot results, not a claim of deployment-level legal accuracy. Review retrieval and generation limitations above before comparison or publication.
