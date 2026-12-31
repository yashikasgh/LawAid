# LawAid open research gates

**Official benchmark BLOCKED. External annotation HOLD.** These are documented
project statuses. The dossier does not grant approval or change any gate.

## Outstanding decisions

| Gate | Required evidence |
|---|---|
| Statutory corpus | Qualified legal review of edition, amendments, commencement and unresolved exclusions. Step 2G records 339 provisional candidate records, 19 excluded unresolved sections and zero qualified legal approvals. |
| Corpus deployment | Approved checksum and scope, separately built statutory-only research index, pinned model and corpus identifiers in all experiment configs. The exploratory snapshot is enriched and unapproved. |
| Case fidelity | Qualified criminal-law review of each narrative and material facts, including complaint-time perspective and uncertainty. |
| Privacy | Case-wise custodian decision on residual re-identification risk. Public judgments do not make narratives anonymous. |
| Institutional governance | Documented ethics/data-governance determination, approved secure access, retention and deletion controls. |
| Reviewers | Two independently verified qualified annotators and a separate adjudicator, with conflict checks and confidentiality commitments. |
| Gold labels | Independent submissions and human adjudication. No gold labels or agreement statistics are available for these results. |
| Benchmark freeze | Frozen approved corpus, case/query and label versions, split policy, metrics, configurations and checksums. No official scored run until approvals are documented. |

The project approval tracker marks the corresponding controls pending.
The pilot closeout states that original FIRs were not separately obtained.
The provisional statutory candidate is not the 536-record exploratory index.
The local consolidated source described in Step 2G is labelled as of
6 October 2025. Its completeness as a current legal baseline is unapproved.

## Interpretation limits for a paper

- Eight selected judgment-derived narratives cannot support population-level
  conclusions. Selection and privacy transformations may affect the queries.
- Enriched text and metadata can influence both lexical and dense retrieval.
  The statutory-only candidate has not been substituted into these results.
- No adjudicated relevance labels were used. Overlap and Kendall correlation
  measure agreement between rankings, not correctness.
- The Step 4C E4 path returned dense-only candidates and bypassed configured
  RRF. Step 4F mixed lexical and dense distance semantics and is superseded.
- Step 4H canonical-title matching returned no candidates. No contribution
  from that channel can be inferred from this pilot.
- Step 4I and 4J reuse fixed saved candidates. Their results do not measure
  fresh retrieval, robustness across model versions, or deployment latency.
- Kendall τ is conditional on shared top-20 membership. Missing sections are
  tracked separately. No statistical superiority test was performed.
- The 0.1 bonus is a tested setting, not an established optimum. Further
  selection requires approved development labels and a locked evaluation set.

## Evidence references

The current project records include
`research/LAW AID_HUMAN_APPROVAL_TRACKER.csv`,
`research/BNS_STEP2G_CORPUS_CANDIDATE_MANIFEST.json`,
`research/BNS_STEP2G_FINAL_CLOSEOUT_REPORT.md`,
`research/PILOT_FINAL_BENCHMARK_DATASET_MANIFEST.json` and
`research/PILOT_STEP3_FINAL_CLOSEOUT_REPORT.md`.
Approval status is based on those records and the saved experiment manifests.
