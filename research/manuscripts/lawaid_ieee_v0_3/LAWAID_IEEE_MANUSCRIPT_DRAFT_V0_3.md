# LawAid Section Retrieval and Score Provenance in an Exploratory Legal Assistance System

**[AUTHOR NAMES TO BE PROVIDED]**

**[AFFILIATIONS AND CORRESPONDING AUTHOR CONTACT TO BE PROVIDED]**

## Abstract

LawAid retrieves candidate provisions of the Bharatiya Nyaya Sanhita (BNS) from complaint narratives. This paper examines the behavior of its section-level retrieval and fusion components using eight selected, judgment-derived complaint-time narratives and a fixed exploratory Chroma snapshot. We trace a scoring defect in which a lexical distance proxy entered the semantic bonus and examine a source-aware correction through fixed-candidate replays. The corrected run returned no canonical-title candidates. Across seven bonus weights, ranking stability varied with the weight; these observations do not establish a preferred setting. Standard and diminishing-weight reciprocal rank fusion had mean top-20 Jaccard overlap of 0.976, while adding a 0.1 bonus derived from measured dense distances yielded 0.636 relative to diminishing fusion without the bonus. These are ranking-agreement measurements. The pilot lacks adjudicated legal labels and cannot establish legal retrieval accuracy. The official benchmark remains blocked pending legal, privacy and institutional approvals.

**Index Terms** legal information retrieval, reciprocal rank fusion, dense retrieval, score provenance, exploratory evaluation.

## I. Introduction

A complaint narrative may refer to an incident without using the wording of a statutory provision. LawAid presents candidate BNS sections for further examination. This study examines how lexical evidence, dense distances and section-level fusion affect the ordering of those candidates. It does not evaluate the correctness of legal conclusions.

The contributions are a trace of the executed retrieval paths, an audit of a score-provenance defect, and controlled scoring replays over saved candidates. The study distinguishes changes to rankings from evidence of relevance. The latter requires independent legal annotation that has yet to be completed.

## II. Related Work

BM25 belongs to the probabilistic relevance framework for lexical retrieval [1]. Dense passage retrieval represents questions and passages in a vector space [2]. Reciprocal rank fusion (RRF) combines rankings through reciprocal rank terms [3]. The Nomic Embed report describes an embedding model family [4]. Legal-domain pretraining has been studied through adaptations of BERT [5]. Bilingual BSARD provides French and Dutch statutory retrieval questions [6], while LePaRD studies retrieval of cited judicial passages [7]. These tasks motivate careful definition of the retrieval unit and labels. Retrieval-augmented generation connects retrieved context to generation [8], which is outside the present evaluation. LawAid uses a local embedding service and a project-specific diminishing-weight extension of RRF. The LawAid experiments identify the deployed artifact by an Ollama tag and digest. The report alone does not establish the exact identity of that artifact.

## III. System and Retrieval Architecture

The incident pipeline sanitizes input, extracts entities, forms queries, retrieves BNS candidates and can group clause documents by parent section using RRF. It can pack retrieved context for the legal analysis component or return a deterministic retrieval fallback when analysis is skipped. The active path depends on pipeline options. These application capabilities are outside the generation evaluation scope of this study.

The research runner uses an isolated snapshot and explicit query embeddings for dense retrieval. It checks the model identity and dimension against collection metadata. The source-aware Step 4H wrapper invokes dense, exact canonical-title and keyword channels separately. The keyword helper scores title and text matches and emits a heuristic distance proxy. It is distinct from the BM25 baseline. No cross-encoder or language-model generation was evaluated.

The snapshot contains 536 records representing 358 sections. Its logical content SHA-256 is eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e. The collection is lawaid_step4_exploratory_v1 in evaluation/data/chroma_lawaid_step4_exploratory_v1. The model tag is nomic-embed-text:latest, with 768 dimensions and digest 0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f. The stored corpus includes local enrichment whose legal provenance remains unapproved. It differs from the separate provisional 339-record statutory-only candidate, which excludes 19 unresolved sections and has no qualified legal approvals. That candidate was not used in these experiments.

## IV. Methods

### A. Pilot and Experimental Units

The project closeout describes the eight v2 narratives as judgment-derived complaint-time summaries. They are not original FIR documents. Original FIRs were not separately obtained. The narratives remain subject to case-wise legal-fidelity and privacy approval. No independent annotation, agreement measurement or adjudication is claimed.

The reporting unit is a unique section. The runners fetch up to 60 documents per list and retain up to 20 ranked sections. Duplicate documents from the same section are collapsed. In fusion, the best document rank per section and channel is retained.

### B. Ranking Functions

E1 reuses BM25 rankings with k1 = 1.5 and b = 0.75. E2 uses a single dense query. E3 starts with the sanitized query and appends at most one query made by joining matched controlled-offence categories. Matching uses case-folded text and word-boundary guards around the fixed expressions. Empty and duplicate queries are removed. Four saved cases used one query and four used two. The section reranker retains the best rank per query and adds 0.1 times max(0, 1 − d_min/2), where d_min is the smallest candidate distance for the section. The dense path passes Chroma distances through to the reranker. The isolated snapshot uses squared L2, as checked in 4H. The E3 path checks embedding dimension but the inspected code and saved E3 outputs do not establish unit-norm checks. Its distance transform therefore cannot be assumed to be measured cosine similarity. Step 4C E4 returned only dense candidates and bypassed the configured fusion path.

For channel rank r starting at 1, standard RRF sums 1/(60 + r). The project variant sorts these terms in descending order and applies weights 1, 0.5, 0.25 and 0.125. The two-channel replays use at most the first two weights. Step 4H adds 0.1 times max(0, 1 − d/2) only when a measured dense squared-L2 distance d exists. For unit vectors, 1 − d/2 equals cosine similarity up to numerical error. The implementation clips negative values to zero. Both dense-only and mixed dense/keyword sections receive a bonus when a measured dense distance is present. Keyword-only sections receive zero. The run recorded document and query norm checks. Final scores are rounded to six decimals before stable sorting.

### C. Provenance Correction and Replay Design

Step 4F passed lexical and dense distances into a shared minimum-distance calculation. The lexical floor of 0.12 generated a nominal similarity of 0.94 and a bonus of 0.094. This affected 158 of 160 final case-section results, including 43 mixed-source results. The Step 4F semantic interpretation is invalid and superseded.

Step 4H restricts the semantic term to measured dense distances. Keyword-only sections have null dense similarity and zero bonus. The saved candidate union contained 505 case-section pairs, including 171 keyword-only pairs. All 505 provenance checks passed. The saved dense candidate lists in 4F and 4H differ in order or identifiers, so their end-to-end difference cannot isolate the scoring correction.

Step 4I reuses E2 as A. B uses standard dense/keyword RRF, C uses diminishing-weight RRF, and D adds the 0.1 bonus from measured dense distances, including for mixed-source sections. Keyword-only sections receive zero. B through D use identical saved 4H candidates. Step 4J holds the weighted RRF components fixed and varies the bonus from 0 to 0.2. The zero setting reproduces C and 0.1 reproduces D and 4H. Neither replay performs new retrieval.

### D. Measurements

For each case, Jaccard overlap is the intersection size of two top-k section sets divided by their union size. We report means across the eight cases. Step 4J also reports median top-20 Jaccard and Kendall rank correlation on shared top-20 sections. The correlation uses only shared top-20 IDs. The implementation counts concordant pairs of their unique ordinal positions and computes (2C − P)/P, where C is the concordant count and P is the number of pairs. This is tau-a on these ordinal ranks. Equal scores are resolved by the ranking order before correlation, so score ties are not treated as tied ranks and no tie correction is applied. Fewer than two shared IDs yield no value. The reported mean is the unweighted arithmetic mean of available case correlations. Timings are recorded workflow totals or in-memory replay times as specified below. No relevance-dependent metric is computed.

## V. Results

### A. Channel Participation

Step 4H returned 60 dense and 60 keyword documents per case. Canonical-title matching returned zero candidates across all eight cases. Of the 160 final case-section pairs, 120 were dense-only and 40 were mixed dense/keyword. No keyword-only pair entered the final top 20. These counts describe participation and do not establish the usefulness of a channel.

### B. Scoring Ablation

Table I reports mean Jaccard overlap. The B–C comparison changes rank weights with the same candidate pool. C–D changes the bonus alone. Their top-20 overlaps were 0.976 and 0.636, respectively. A–B changes both candidate availability and the scoring rule.

**Table I. Step 4I mean section overlap**

| Pair | J@5 | J@10 | J@20 |
|---|---:|---:|---:|
| A–B | 0.158 | 0.336 | 0.478 |
| A–C | 0.227 | 0.377 | 0.485 |
| A–D | 0.517 | 0.620 | 0.765 |
| B–C | 0.804 | 0.845 | 0.976 |
| B–D | 0.440 | 0.592 | 0.636 |
| C–D | 0.537 | 0.654 | 0.636 |

### C. Bonus Sensitivity

Table II compares each weight with zero bonus. Mean top-five overlap decreased from 0.833 at 0.025 to 0.421 at 0.150 and 0.200. Mean shared-section Kendall correlation declined across the tested nonzero weights. These observations concern ranking stability. They do not identify an optimal weight.

**Table II. Step 4J sensitivity**

| Weight | J@5 | J@10 | J@20 | τ |
|---:|---:|---:|---:|---:|
| 0.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| 0.025 | 0.833 | 0.761 | 0.652 | 0.949 |
| 0.050 | 0.631 | 0.726 | 0.652 | 0.877 |
| 0.075 | 0.601 | 0.726 | 0.652 | 0.825 |
| 0.100 | 0.537 | 0.654 | 0.636 | 0.744 |
| 0.150 | 0.421 | 0.578 | 0.636 | 0.612 |
| 0.200 | 0.421 | 0.531 | 0.628 | 0.564 |

### D. Timing

Tables III and IV separate historical workflow totals from in-memory scoring. The 4H total includes model verification, embedding, retrieval, raw-distance checks and fusion. The timings are not controlled retrieval-only measurements. Table III contains historical workflow totals, including reused E1 timing. The Step 4H total cannot be interpreted as isolated retrieval latency. Table IV contains only in-memory selection and scoring replay times, with no new retrieval. These single-pass observations do not establish deployment throughput.

**Table III. Recorded workflow time in milliseconds**

| Run | Mean ms | Scope |
|---|---:|---|
| 4C E1 | 143.298 | Reused BM25 |
| 4C E2 | 288.678 | Workflow |
| 4C E3 | 328.708 | Workflow |
| 4C E4 | 288.157 | Superseded dense-only execution; not a valid hybrid E4 result. |
| 4H E4 | 2029.407 | Checks and workflow |
**Table IV. In-memory replay time in milliseconds**

| Run | Mean ms | Scope |
|---|---:|---|
| 4I A | 0.072 | Selection |
| 4I B | 0.677 | Scoring |
| 4I C | 0.558 | Scoring |
| 4I D | 0.728 | Scoring |

## VI. Threats to Validity

The pilot is small and selected from judgment-derived summaries. Privacy transformations and the difference from original FIR language can change retrieval behavior. The enriched corpus may expose terms and metadata that affect rankings. A provisional statutory-only candidate has not been approved or used in these experiments. The study does not establish legal currency or generalization.

The absence of adjudicated labels prevents relevance evaluation. Step 4J varied the similarity-bonus weight across seven settings from 0 to 0.2. Candidate depth, the RRF constant, query-variant generation, corpus composition and embedding model were held fixed or not varied in that replay. Their effects were not evaluated. Section collapse and tie rules also affect the definition of the reported rankings. Kendall correlation excludes sections not shared by both lists. The fixed-pool replays cannot estimate retrieval latency or behavior under different models and corpora. Timing scopes differ across runs, and there is no controlled repeated latency experiment.

Four matters require human approval or completion. (1) Legal reviewers must approve statutory scope, currency and provenance. (2) Qualified criminal-law reviewers must verify complaint-time narrative fidelity. (3) Two independent annotators and a separate adjudicator must produce and resolve labels before relevance evaluation. (4) Privacy custodians and institutional authorities must decide residual disclosure risk and governance. No reviewer distribution is approved. The official benchmark remains blocked.

## VII. Conclusion

The saved runs show that score provenance matters for interpreting section rankings. The source-aware correction prevents lexical distance proxies from supplying semantic bonuses. Fixed-candidate replays show sensitivity to the dense bonus and limited top-20 membership change between standard and diminishing RRF in this pilot. Future relevance evaluation requires an approved statutory corpus, independently annotated and adjudicated cases, and frozen development and test protocols.

## References

[1] S. Robertson and H. Zaragoza, “The Probabilistic Relevance Framework: BM25 and Beyond,” Foundations and Trends in Information Retrieval, vol. 4, nos. 1–2, pp. 1–174, 2009, doi: 10.1561/1500000019.

[2] V. Karpukhin et al., “Dense Passage Retrieval for Open-Domain Question Answering,” in Proceedings of EMNLP, 2020, pp. 6769–6781, doi: 10.18653/v1/2020.emnlp-main.550.

[3] G. V. Cormack, C. L. A. Clarke, and S. Büttcher, “Reciprocal rank fusion outperforms Condorcet and individual rank learning methods,” in Proceedings of the 32nd International ACM SIGIR Conference on Research and Development in Information Retrieval, 2009, pp. 758–759, doi: 10.1145/1571941.1572114.

[4] Z. Nussbaum, J. X. Morris, B. Duderstadt, and A. Mulyar, “Nomic Embed: Training a Reproducible Long Context Text Embedder,” technical report, 2024. [Online]. Available: https://static.nomic.ai/reports/2024_Nomic_Embed_Text_Technical_Report.pdf

[5] I. Chalkidis, M. Fergadiotis, P. Malakasiotis, N. Aletras, and I. Androutsopoulos, “LEGAL-BERT: The Muppets straight out of Law School,” in Findings of the Association for Computational Linguistics: EMNLP 2020, 2020, pp. 2898–2904, doi: 10.18653/v1/2020.findings-emnlp.261.

[6] E. Lotfi, N. Banar, N. Yuzbashyan, and W. Daelemans, “Bilingual BSARD: Extending Statutory Article Retrieval to Dutch,” in Proceedings of the 1st Regulatory NLP Workshop, 2025, pp. 10–21. [Online]. Available: https://aclanthology.org/2025.regnlp-1.3/

[7] R. Mahari, D. Stammbach, E. Ash, and A. Pentland, “LePaRD: A Large-Scale Dataset of Judicial Citations to Precedent,” in Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics, vol. 1, 2024, pp. 9863–9877, doi: 10.18653/v1/2024.acl-long.532.

[8] P. Lewis et al., “Retrieval-augmented generation for knowledge-intensive NLP tasks,” in Advances in Neural Information Processing Systems, vol. 33, 2020. [Online]. Available: https://proceedings.neurips.cc/paper/2020/hash/6b493230-Abstract.html
