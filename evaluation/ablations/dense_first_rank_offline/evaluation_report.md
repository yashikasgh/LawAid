# LawAid AI Legal Accuracy Evaluation Report

**Total Benchmark Cases**: 30
**Evaluation Mode(s)**: offline_deterministic_baseline
**Evaluation Methodology**: BNS RAG evaluation over 30 cases; generation mode is reported above. Retrieval metrics are N/A because no measured retrieval backend was available in this prediction artifact.

**Retrieval backend statuses**: unavailable=30

**Evaluation limitation**: no retrieval backend returned a usable candidate set. Section-classification counts below describe empty-context pipeline output and must not be read as model-quality scores.

## 1. Executive Summary Metrics

| Metric | Value |
| :--- | :---: |
| **True Positives (TP)** | 0 |
| **False Positives (FP)** | 0 |
| **False Negatives (FN)** | 35 |
| **Precision (Micro)** | 0.0000 (0.00%) |
| **Recall (Micro)** | 0.0000 (0.00%) |
| **F1 Score (Micro)** | 0.0000 (0.00%) |
| **Exact-Match Accuracy** | 0.0667 (6.67%) [2/30] |
| **Retrieval Recall@5 / @10 / MRR** | Not available in this prediction artifact |
| **End-to-end latency p50 / p95 (s)** | 0.330 / 0.370 |
| **PII redaction cost p50 / p95 (ms)** | 0.084 / 0.098 |
| **Provider failures / cooldown skips** | 0 / 0 |
| **False-Positive Rate** | 0.0000 (0.00%) |
| **False-Negative Rate** | 1.0000 (100.00%) |
| **Uncertainty F1 Score** | 0.0000 (0.00%) |

## 2. Category Performance Breakdown

| Category | Total Cases | Exact Matches | Precision | Recall | F1 Score |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Simple theft | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Theft with missing property value | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Theft explicitly below ₹5,000 | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Snatching | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Robbery | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Assault | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Voluntarily causing hurt | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Assault + theft | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Force used specifically to facilitate theft | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Ambiguous force + theft | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Rash driving on public road | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Road accident causing hurt | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Road accident with death | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Wrongful restraint | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Wrongful confinement | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Cheating | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Criminal intimidation | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Criminal breach/misappropriation of property | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Theft by employee/clerk | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Theft in dwelling house | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Organised/petty organised crime scenario | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| False information to public servant | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| A sexual-offence-related case | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| A property-mark offence | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| A case involving grave/sudden provocation | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| A case where important statutory facts are missing | 1 | 1 | 0.0% | 0.0% | **0.0%** |
| A case designed to trigger a likely retrieval false positive | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Another ambiguous case | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| A multi-offence incident | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| A completely unrelated/non-criminal incident | 1 | 1 | 0.0% | 0.0% | **0.0%** |

### Per-category failure counts

| Category | Supported FN | FP | Uncertainty FN | Retrieval misses among supported FN |
| :--- | ---: | ---: | ---: | ---: |
| A case designed to trigger a likely retrieval false positive | 1 | 0 | 0 | 0 |
| A case involving grave/sudden provocation | 1 | 0 | 0 | 0 |
| A case where important statutory facts are missing | 0 | 0 | 0 | 0 |
| A completely unrelated/non-criminal incident | 0 | 0 | 0 | 0 |
| A multi-offence incident | 3 | 0 | 0 | 0 |
| A property-mark offence | 1 | 0 | 0 | 0 |
| A sexual-offence-related case | 1 | 0 | 0 | 0 |
| Ambiguous force + theft | 1 | 0 | 2 | 0 |
| Another ambiguous case | 1 | 0 | 1 | 0 |
| Assault | 1 | 0 | 0 | 0 |
| Assault + theft | 2 | 0 | 0 | 0 |
| Cheating | 1 | 0 | 0 | 0 |
| Criminal breach/misappropriation of property | 1 | 0 | 0 | 0 |
| Criminal intimidation | 1 | 0 | 0 | 0 |
| False information to public servant | 1 | 0 | 0 | 0 |
| Force used specifically to facilitate theft | 2 | 0 | 1 | 0 |
| Organised/petty organised crime scenario | 2 | 0 | 1 | 0 |
| Rash driving on public road | 1 | 0 | 0 | 0 |
| Road accident causing hurt | 2 | 0 | 0 | 0 |
| Road accident with death | 2 | 0 | 0 | 0 |
| Robbery | 1 | 0 | 0 | 0 |
| Simple theft | 1 | 0 | 0 | 0 |
| Snatching | 1 | 0 | 0 | 0 |
| Theft by employee/clerk | 1 | 0 | 0 | 0 |
| Theft explicitly below ₹5,000 | 1 | 0 | 0 | 0 |
| Theft in dwelling house | 1 | 0 | 2 | 0 |
| Theft with missing property value | 1 | 0 | 1 | 0 |
| Voluntarily causing hurt | 1 | 0 | 0 | 0 |
| Wrongful confinement | 1 | 0 | 0 | 0 |
| Wrongful restraint | 1 | 0 | 0 | 0 |

## 3. Error & Failure Diagnostic Analysis

- **Retrieval Failures**: 0 measured instances (expected section not present in candidate pool).
- **Generation/Evaluator Failures**: 0 measured instances (section was retrieved but omitted from supported predictions).
- **Missing-Fact Handling Failures**: 6 instances.
  - Case T02 (Theft with missing property value): Expected uncertainty for ['303'] missed.
  - Case T09 (Force used specifically to facilitate theft): Expected uncertainty for ['309'] missed.
  - Case T10 (Ambiguous force + theft): Expected uncertainty for ['134', '309'] missed.
  - Case T20 (Theft in dwelling house): Expected uncertainty for ['331', '329'] missed.
  - Case T21 (Organised/petty organised crime scenario): Expected uncertainty for ['111'] missed.
  - Case T28 (Another ambiguous case): Expected uncertainty for ['303'] missed.

## 4. Evaluation Interpretation

These metrics describe the saved prediction artifact in mode(s): `offline_deterministic_baseline`. They are descriptive pilot results, not a claim of deployment-level legal accuracy. Review retrieval and generation limitations above before comparison or publication.
