# LawAid AI Legal Accuracy Evaluation Report

**Total Benchmark Cases**: 30
**Evaluation Mode(s)**: offline_deterministic_baseline
**Evaluation Methodology**: BNS RAG evaluation over 30 cases; generation mode is reported above. Retrieval metrics use measured candidate ranks; 0 cases were marked N/A because their retrieval backend was unavailable.

**Retrieval backend statuses**: measured=30

## 1. Executive Summary Metrics

| Metric | Value |
| :--- | :---: |
| **True Positives (TP)** | 15 |
| **False Positives (FP)** | 2 |
| **False Negatives (FN)** | 20 |
| **Precision (Micro)** | 0.8824 (88.24%) |
| **Recall (Micro)** | 0.4286 (42.86%) |
| **F1 Score (Micro)** | 0.5769 (57.69%) |
| **Exact-Match Accuracy** | 0.4000 (40.00%) [12/30] |
| **Retrieval Recall@5 (macro)** | 0.2778 (27.78%) |
| **Retrieval Recall@10 (macro)** | 0.3889 (38.89%) |
| **Retrieval MRR (macro)** | 0.1981 |
| **End-to-end latency p50 / p95 (s)** | 0.530 / 0.680 |
| **PII redaction cost p50 / p95 (ms)** | 0.066 / 0.127 |
| **Provider failures / cooldown skips** | 0 / 0 |
| **False-Positive Rate** | 0.1176 (11.76%) |
| **False-Negative Rate** | 0.5714 (57.14%) |
| **Uncertainty F1 Score** | 0.1111 (11.11%) |

## 2. Category Performance Breakdown

| Category | Total Cases | Exact Matches | Precision | Recall | F1 Score |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Simple theft | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Theft explicitly below ₹5,000 | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Voluntarily causing hurt | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Ambiguous force + theft | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Criminal breach/misappropriation of property | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Organised/petty organised crime scenario | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| False information to public servant | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| A property-mark offence | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| A case involving grave/sudden provocation | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| Another ambiguous case | 1 | 1 | 100.0% | 100.0% | **100.0%** |
| A multi-offence incident | 1 | 0 | 100.0% | 66.7% | **80.0%** |
| Road accident with death | 1 | 0 | 100.0% | 50.0% | **66.7%** |
| Theft by employee/clerk | 1 | 0 | 50.0% | 100.0% | **66.7%** |
| Theft with missing property value | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Snatching | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Robbery | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Assault | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Assault + theft | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Force used specifically to facilitate theft | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Rash driving on public road | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Road accident causing hurt | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Wrongful restraint | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Wrongful confinement | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Cheating | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Criminal intimidation | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| Theft in dwelling house | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| A sexual-offence-related case | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| A case where important statutory facts are missing | 1 | 1 | 0.0% | 0.0% | **0.0%** |
| A case designed to trigger a likely retrieval false positive | 1 | 0 | 0.0% | 0.0% | **0.0%** |
| A completely unrelated/non-criminal incident | 1 | 1 | 0.0% | 0.0% | **0.0%** |

### Per-category failure counts

| Category | Supported FN | FP | Uncertainty FN | Retrieval misses among supported FN |
| :--- | ---: | ---: | ---: | ---: |
| A case designed to trigger a likely retrieval false positive | 1 | 0 | 0 | 1 |
| A case involving grave/sudden provocation | 0 | 0 | 0 | 0 |
| A case where important statutory facts are missing | 0 | 0 | 0 | 0 |
| A completely unrelated/non-criminal incident | 0 | 0 | 0 | 0 |
| A multi-offence incident | 1 | 0 | 0 | 1 |
| A property-mark offence | 0 | 0 | 0 | 0 |
| A sexual-offence-related case | 1 | 0 | 0 | 1 |
| Ambiguous force + theft | 0 | 0 | 2 | 0 |
| Another ambiguous case | 0 | 0 | 0 | 0 |
| Assault | 1 | 1 | 0 | 1 |
| Assault + theft | 2 | 0 | 0 | 2 |
| Cheating | 1 | 0 | 0 | 1 |
| Criminal breach/misappropriation of property | 0 | 0 | 0 | 0 |
| Criminal intimidation | 1 | 0 | 0 | 1 |
| False information to public servant | 0 | 0 | 0 | 0 |
| Force used specifically to facilitate theft | 2 | 0 | 1 | 2 |
| Organised/petty organised crime scenario | 0 | 0 | 1 | 0 |
| Rash driving on public road | 1 | 0 | 0 | 1 |
| Road accident causing hurt | 2 | 0 | 0 | 2 |
| Road accident with death | 1 | 0 | 0 | 1 |
| Robbery | 1 | 0 | 0 | 1 |
| Simple theft | 0 | 0 | 0 | 0 |
| Snatching | 1 | 0 | 0 | 1 |
| Theft by employee/clerk | 0 | 1 | 0 | 0 |
| Theft explicitly below ₹5,000 | 0 | 0 | 0 | 0 |
| Theft in dwelling house | 1 | 0 | 2 | 1 |
| Theft with missing property value | 1 | 0 | 1 | 0 |
| Voluntarily causing hurt | 0 | 0 | 0 | 0 |
| Wrongful confinement | 1 | 0 | 0 | 1 |
| Wrongful restraint | 1 | 0 | 0 | 1 |

## 3. Error & Failure Diagnostic Analysis

- **Retrieval Failures**: 19 measured instances (expected section not present in candidate pool).
  - Case T04 (Snatching): Section 304 failed retrieval.
  - Case T05 (Robbery): Section 309 failed retrieval.
  - Case T06 (Assault): Section 130 failed retrieval.
  - Case T08 (Assault + theft): Section 303 failed retrieval.
  - Case T08 (Assault + theft): Section 134 failed retrieval.
  - Case T09 (Force used specifically to facilitate theft): Section 134 failed retrieval.
  - Case T09 (Force used specifically to facilitate theft): Section 304 failed retrieval.
  - Case T11 (Rash driving on public road): Section 281 failed retrieval.
  - Case T12 (Road accident causing hurt): Section 125 failed retrieval.
  - Case T12 (Road accident causing hurt): Section 281 failed retrieval.
  - Case T13 (Road accident with death): Section 281 failed retrieval.
  - Case T14 (Wrongful restraint): Section 126 failed retrieval.
  - Case T15 (Wrongful confinement): Section 127 failed retrieval.
  - Case T16 (Cheating): Section 318 failed retrieval.
  - Case T17 (Criminal intimidation): Section 351 failed retrieval.
  - Case T20 (Theft in dwelling house): Section 305 failed retrieval.
  - Case T23 (A sexual-offence-related case): Section 78 failed retrieval.
  - Case T27 (A case designed to trigger a likely retrieval false positive): Section 281 failed retrieval.
  - Case T29 (A multi-offence incident): Section 115 failed retrieval.
- **Generation/Evaluator Failures**: 1 measured instances (section was retrieved but omitted from supported predictions).
  - Case T02 (Theft with missing property value): Section 303 was retrieved but not marked supported.
- **Missing-Fact Handling Failures**: 4 instances.
  - Case T02 (Theft with missing property value): Expected uncertainty for ['303'] missed.
  - Case T09 (Force used specifically to facilitate theft): Expected uncertainty for ['309'] missed.
  - Case T20 (Theft in dwelling house): Expected uncertainty for ['331', '329'] missed.
  - Case T21 (Organised/petty organised crime scenario): Expected uncertainty for ['111'] missed.

## 4. Evaluation Interpretation

These metrics describe the saved prediction artifact in mode(s): `offline_deterministic_baseline`. They are descriptive pilot results, not a claim of deployment-level legal accuracy. Review retrieval and generation limitations above before comparison or publication.
