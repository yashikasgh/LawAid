# LawAid AI Legal Accuracy Evaluation Report

**Total Benchmark Cases**: 30
**Evaluation Mode(s)**: offline_deterministic_baseline
**Evaluation Methodology**: BNS RAG evaluation over 30 cases; generation mode is reported above. Retrieval metrics are N/A because no measured retrieval backend was available in this prediction artifact.

**Retrieval backend statuses**: not_recorded=30

## 1. Executive Summary Metrics

| Metric | Value |
| :--- | :---: |
| **True Positives (TP)** | 28 |
| **False Positives (FP)** | 6 |
| **False Negatives (FN)** | 7 |
| **Precision (Micro)** | 0.8235 (82.35%) |
| **Recall (Micro)** | 0.8000 (80.00%) |
| **F1 Score (Micro)** | 0.8116 (81.16%) |
| **Exact-Match Accuracy** | 0.6333 (63.33%) [19/30] |
| **Retrieval Recall@5 / @10 / MRR** | Not available in this prediction artifact |
| **End-to-end latency p50 / p95 (s)** | 0.270 / 0.410 |
| **PII redaction cost p50 / p95 (ms)** | Not recorded |
| **Provider failures / cooldown skips** | Not recorded |
| **False-Positive Rate** | 0.1765 (17.65%) |
| **False-Negative Rate** | 0.2000 (20.00%) |
| **Uncertainty F1 Score** | 0.2857 (28.57%) |

## 2. Category Performance Breakdown

| Category | Total Cases | Exact Matches | Precision | Recall | F1 Score |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Simple theft | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Theft with missing property value | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Theft explicitly below ₹5,000 | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Voluntarily causing hurt | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Ambiguous force + theft | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Rash driving on public road | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Road accident with death | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Wrongful confinement | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Criminal intimidation | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Criminal breach/misappropriation of property | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Theft by employee/clerk | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Organised/petty organised crime scenario | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| False information to public servant | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| A sexual-offence-related case | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| A property-mark offence | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| A case designed to trigger a likely retrieval false positive | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Another ambiguous case | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| A multi-offence incident | 1 | 0 | 75.0% | 100.0% | **85.7%** |
| Assault + theft | 1 | 0 | 66.7% | 100.0% | **80.0%** |
| Force used specifically to facilitate theft | 1 | 0 | 66.7% | 100.0% | **80.0%** |
| A case involving grave/sudden provocation | 1 | 0 | 50.0% | 100.0% | **66.7%** |
| Road accident causing hurt | 1 | 0 | 50.0% | 50.0% | **50.0%** |
| Snatching | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Robbery | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Assault | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Wrongful restraint | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Cheating | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Theft in dwelling house | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| A case where important statutory facts are missing | 1 | 1 | 0.0% | 0.0% | **0.0%** |
| A completely unrelated/non-criminal incident | 1 | 1 | 0.0% | 0.0% | **0.0%** |

### Per-category failure counts

| Category | Supported FN | FP | Uncertainty FN | Retrieval misses among supported FN |
| :--- | ---: | ---: | ---: | ---: |
| A case designed to trigger a likely retrieval false positive | 0 | 0 | 0 | 0 |
| A case involving grave/sudden provocation | 0 | 1 | 0 | 0 |
| A case where important statutory facts are missing | 0 | 0 | 0 | 0 |
| A completely unrelated/non-criminal incident | 0 | 0 | 0 | 0 |
| A multi-offence incident | 0 | 1 | 0 | 0 |
| A property-mark offence | 0 | 0 | 0 | 0 |
| A sexual-offence-related case | 0 | 0 | 0 | 0 |
| Ambiguous force + theft | 0 | 0 | 2 | 0 |
| Another ambiguous case | 0 | 0 | 1 | 0 |
| Assault | 1 | 0 | 0 | 0 |
| Assault + theft | 0 | 1 | 0 | 0 |
| Cheating | 1 | 0 | 0 | 0 |
| Criminal breach/misappropriation of property | 0 | 0 | 0 | 0 |
| Criminal intimidation | 0 | 0 | 0 | 0 |
| False information to public servant | 0 | 0 | 0 | 0 |
| Force used specifically to facilitate theft | 0 | 1 | 0 | 0 |
| Organised/petty organised crime scenario | 0 | 0 | 1 | 0 |
| Rash driving on public road | 0 | 0 | 0 | 0 |
| Road accident causing hurt | 1 | 1 | 0 | 0 |
| Road accident with death | 0 | 0 | 0 | 0 |
| Robbery | 1 | 1 | 0 | 0 |
| Simple theft | 0 | 0 | 0 | 0 |
| Snatching | 1 | 0 | 0 | 0 |
| Theft by employee/clerk | 0 | 0 | 0 | 0 |
| Theft explicitly below ₹5,000 | 0 | 0 | 0 | 0 |
| Theft in dwelling house | 1 | 0 | 2 | 0 |
| Theft with missing property value | 0 | 0 | 0 | 0 |
| Voluntarily causing hurt | 0 | 0 | 0 | 0 |
| Wrongful confinement | 0 | 0 | 0 | 0 |
| Wrongful restraint | 1 | 0 | 0 | 0 |

## 3. Error & Failure Diagnostic Analysis

- **Retrieval Failures**: 0 measured instances (expected section not present in candidate pool).
- **Generation/Evaluator Failures**: 0 measured instances (section was retrieved but omitted from supported predictions).
- **Missing-Fact Handling Failures**: 3 instances.
  - Case T20 (Theft in dwelling house): Expected uncertainty for ['329', '331'] missed.
  - Case T21 (Organised/petty organised crime scenario): Expected uncertainty for ['111'] missed.
  - Case T28 (Another ambiguous case): Expected uncertainty for ['303'] missed.

## 4. Evaluation Interpretation

These metrics describe the saved prediction artifact in mode(s): `offline_deterministic_baseline`. They are descriptive pilot results, not a claim of deployment-level legal accuracy. Review retrieval and generation limitations above before comparison or publication.
