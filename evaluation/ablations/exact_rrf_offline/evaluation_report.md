# LawAid AI Legal Accuracy Evaluation Report

**Total Benchmark Cases**: 30
**Evaluation Mode(s)**: offline_deterministic_baseline
**Evaluation Methodology**: BNS RAG evaluation over 30 cases; generation mode is reported above. Retrieval metrics use measured candidate ranks; 0 cases were marked N/A because their retrieval backend was unavailable.

**Retrieval backend statuses**: measured=30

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
| **Retrieval Recall@5 (macro)** | 0.0000 (0.00%) |
| **Retrieval Recall@10 (macro)** | 0.0000 (0.00%) |
| **Retrieval MRR (macro)** | 0.0000 |
| **End-to-end latency p50 / p95 (s)** | 0.020 / 0.030 |
| **PII redaction cost p50 / p95 (ms)** | 0.062 / 0.089 |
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
| A case designed to trigger a likely retrieval false positive | 1 | 0 | 0 | 1 |
| A case involving grave/sudden provocation | 1 | 0 | 0 | 1 |
| A case where important statutory facts are missing | 0 | 0 | 0 | 0 |
| A completely unrelated/non-criminal incident | 0 | 0 | 0 | 0 |
| A multi-offence incident | 3 | 0 | 0 | 3 |
| A property-mark offence | 1 | 0 | 0 | 1 |
| A sexual-offence-related case | 1 | 0 | 0 | 1 |
| Ambiguous force + theft | 1 | 0 | 2 | 1 |
| Another ambiguous case | 1 | 0 | 1 | 1 |
| Assault | 1 | 0 | 0 | 1 |
| Assault + theft | 2 | 0 | 0 | 2 |
| Cheating | 1 | 0 | 0 | 1 |
| Criminal breach/misappropriation of property | 1 | 0 | 0 | 1 |
| Criminal intimidation | 1 | 0 | 0 | 1 |
| False information to public servant | 1 | 0 | 0 | 1 |
| Force used specifically to facilitate theft | 2 | 0 | 1 | 2 |
| Organised/petty organised crime scenario | 2 | 0 | 1 | 2 |
| Rash driving on public road | 1 | 0 | 0 | 1 |
| Road accident causing hurt | 2 | 0 | 0 | 2 |
| Road accident with death | 2 | 0 | 0 | 2 |
| Robbery | 1 | 0 | 0 | 1 |
| Simple theft | 1 | 0 | 0 | 1 |
| Snatching | 1 | 0 | 0 | 1 |
| Theft by employee/clerk | 1 | 0 | 0 | 1 |
| Theft explicitly below ₹5,000 | 1 | 0 | 0 | 1 |
| Theft in dwelling house | 1 | 0 | 2 | 1 |
| Theft with missing property value | 1 | 0 | 1 | 1 |
| Voluntarily causing hurt | 1 | 0 | 0 | 1 |
| Wrongful confinement | 1 | 0 | 0 | 1 |
| Wrongful restraint | 1 | 0 | 0 | 1 |

## 3. Error & Failure Diagnostic Analysis

- **Retrieval Failures**: 35 measured instances (expected section not present in candidate pool).
  - Case T01 (Simple theft): Section 303 failed retrieval.
  - Case T02 (Theft with missing property value): Section 303 failed retrieval.
  - Case T03 (Theft explicitly below ₹5,000): Section 303 failed retrieval.
  - Case T04 (Snatching): Section 304 failed retrieval.
  - Case T05 (Robbery): Section 309 failed retrieval.
  - Case T06 (Assault): Section 130 failed retrieval.
  - Case T07 (Voluntarily causing hurt): Section 115 failed retrieval.
  - Case T08 (Assault + theft): Section 303 failed retrieval.
  - Case T08 (Assault + theft): Section 134 failed retrieval.
  - Case T09 (Force used specifically to facilitate theft): Section 134 failed retrieval.
  - Case T09 (Force used specifically to facilitate theft): Section 304 failed retrieval.
  - Case T10 (Ambiguous force + theft): Section 303 failed retrieval.
  - Case T11 (Rash driving on public road): Section 281 failed retrieval.
  - Case T12 (Road accident causing hurt): Section 125 failed retrieval.
  - Case T12 (Road accident causing hurt): Section 281 failed retrieval.
  - Case T13 (Road accident with death): Section 106 failed retrieval.
  - Case T13 (Road accident with death): Section 281 failed retrieval.
  - Case T14 (Wrongful restraint): Section 126 failed retrieval.
  - Case T15 (Wrongful confinement): Section 127 failed retrieval.
  - Case T16 (Cheating): Section 318 failed retrieval.
  - Case T17 (Criminal intimidation): Section 351 failed retrieval.
  - Case T18 (Criminal breach/misappropriation of property): Section 316 failed retrieval.
  - Case T19 (Theft by employee/clerk): Section 306 failed retrieval.
  - Case T20 (Theft in dwelling house): Section 305 failed retrieval.
  - Case T21 (Organised/petty organised crime scenario): Section 112 failed retrieval.
  - Case T21 (Organised/petty organised crime scenario): Section 304 failed retrieval.
  - Case T22 (False information to public servant): Section 217 failed retrieval.
  - Case T23 (A sexual-offence-related case): Section 78 failed retrieval.
  - Case T24 (A property-mark offence): Section 346 failed retrieval.
  - Case T25 (A case involving grave/sudden provocation): Section 136 failed retrieval.
  - Case T27 (A case designed to trigger a likely retrieval false positive): Section 281 failed retrieval.
  - Case T28 (Another ambiguous case): Section 314 failed retrieval.
  - Case T29 (A multi-offence incident): Section 331 failed retrieval.
  - Case T29 (A multi-offence incident): Section 305 failed retrieval.
  - Case T29 (A multi-offence incident): Section 115 failed retrieval.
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
