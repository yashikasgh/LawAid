# Proposed corrections for a later manuscript revision

These are recommendations only. Draft v0.1 remains unchanged.

| Priority | Location | Proposed correction | Basis |
|---|---|---|---|
| High | IV-B | State that 4C E3 uses the shared diminishing-weight section reranker with a 0.1 best-similarity bonus. | `ai/rag/retrieval/reranker.py:178–183` and the dossier methods table. |
| High | Abstract, IV-B, IV-C | Replace “dense-only bonus” with “bonus from measured dense distance, including mixed-source sections.” State that keyword-only sections receive zero. | `step4h_scores.py:34–39, 58–67`; 4H has 40 mixed final rows. |
| High | III, VI | Keep the enriched 536-record snapshot distinct from the unapproved 339-record statutory-only candidate. Do not describe either as a fully current legally approved corpus. | `research/BNS_STEP2G_FINAL_CLOSEOUT_REPORT.md` and the open-gates record. |
| High | IV-A, VI | Attribute complaint-time fidelity to project preparation and retain the need for qualified case-wise review. Original FIRs were not separately obtained. | `research/PILOT_STEP3_FINAL_CLOSEOUT_REPORT.md`. |
| Medium | IV-B | Call the transformation clipped cosine for unit vectors. The identity is approximate for recorded near-unit vectors. | 4H configuration and norm range in its manifest. |
| Medium | III, IV | Identify executed source revision and environment if recoverable. Current code and run manifests do not establish a pinned historical source revision. | Dossier lineage scope and missing-information register. |
| Medium | V-D | Label 4C E1 as historical reused timing, 4H as end-to-end checks plus workflow, and 4I as in-memory replay. Avoid speed claims. | 4C latency, 4H latency and 4I execution-time CSVs. |
| Medium | References | Decide whether to cite the 2024 Nomic report or the later journal version. Confirm [3] publisher details if the venue requires them. | Nomic report and preprint record, SIGIR program and author-hosted paper. |
| Pending | Author block and submission | Supply authors, affiliations, venue rules and approvals. | Missing-information register and open research gates. |

Do not add accuracy, precision, recall, F1, MRR or nDCG results without
adjudicated labels and a frozen approved protocol. Do not claim the 0.1
weight is optimal, or that public judgments make the narratives anonymous.
No gate is approved by this audit.
