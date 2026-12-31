# LawAid research master readiness — Steps 3–6

Assessment date: 2026-12-30. Evidence is limited to repository artifacts and local checks described below. No cloud LLM calls, public-record lookups, annotation solicitation, official benchmark, or ablation run was performed. Step 4 exploratory retrieval is reported separately below.

## Decision

**Highest legitimately completed stage: TECHNICALLY PREPARED.** Human validation and empirical research remain blocked. Do not describe the 8-case pilot as a gold-standard benchmark or claim comparative retrieval performance.

| Dependency / stage | Status | Evidence | Blocking reason / next action |
|---|---|---|---|
| Statutory corpus approval | **BLOCKED** | Step 2G final closeout and candidate manifest: 339-record candidate, 19 unresolved sections excluded, checksum `5cf89033a2ec0d2d02148ed62f0b7803a377e440d5559bc9334331330ba8eefb`, 0 qualified legal approvals. | Qualified reviewer must complete source, amendment, commencement, and edition review. Candidate is not current-law baseline. |
| Existing research index | **BLOCKED as experiment corpus** | Build report records collection `lawaid_research_nomic_v1`, 536 documents / 358 sections, 768 dimensions, `nomic-embed-text:latest`, digest `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`. | Index was created from `documents.json` filtered with `bns_sections_enriched.json`; enrichment provenance is not established. This is not the approved 339-section statutory-only candidate. Do not modify or use as final corpus. |
| Privacy and case legal-fidelity approvals | **PENDING HUMAN APPROVAL** | Eight-row approval register has no completed approval; prior Step 3 closeout says HOLD. | Custodian, legal-fidelity, institutional, and secure-access decisions need documentary evidence. Provisional classes: 001/003 conditional; 002/004/006/008 restricted; 010/011 restricted sensitive. No case is cleared for external sharing. |
| Reviewer qualification and access | **PENDING HUMAN APPROVAL** | Reviewer-role register is blank except role/responsibility and PENDING. | Confirm two qualified independent annotators, separate adjudicator, statutory reviewer, privacy custodian, confidentiality terms, controlled access, and retention/deletion. |
| v2 packets | **TECHNICALLY PREPARED** | Both v2 packet files hash to `d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a`; 8 IDs match, content matches, labels blank. | Verification does not itself authorize sharing. Original FIRs were not separately obtained; cases are judgment-derived complaint-time summaries. |
| Independent annotations | **NOT STARTED** | Benchmark annotator files are empty; no submitted human annotations found in the prepared v1 scaffold. | Do not create labels until approvals and approved pinned statutory reference exist. |
| Adjudication / gold labels | **NOT STARTED** | Adjudicated file is empty; no adjudicator approval or submissions. | Requires two original independent submissions and separate human adjudication. |
| Train/test split | **NOT STARTED** | Manifest records `NOT_CREATED`. | Eight selected cases are an exploratory pilot. Do not create arbitrary split. |
| E1–E4 exploratory execution | **PARTIALLY COMPLETE** | E1 BM25 ran on a separate 536-record snapshot for 8/8 queries and returned top 20 section-level results. E2–E4 stopped before query embedding because local Ollama model-list verification timed out. Snapshot count/content hashes match original before and after. | Descriptive engineering evidence only. The copied corpus is enriched and unapproved; no legal accuracy metrics or inter-method comparison are available. |
| Official E1–E4 benchmark execution | **BLOCKED** | `evaluation/results/lawaid_e1_e4/experiment_manifest.json` remains `BLOCKED_NO_BENCHMARK_RUNS`; current gate manifest remains pending. | Corpus approval, privacy/legal approval, adjudicated relevance labels, frozen queries/configuration, and a new approved corpus collection are absent. |
| Ablation execution | **BLOCKED** | Existing `evaluation/ablations/*_offline` outputs are explicitly offline deterministic baseline reports; old live diagnostic is lexical-fallback-only with failed generation. | They are not a controlled research ablation over an approved corpus and gold labels. See ablation plan. |
| Manuscript | **NOT STARTED as an IEEE manuscript** | Repository contains preparation notes and technical planning documents, but no IEEE manuscript source, bibliography file, or selected conference template was found. | Results, citations, author approvals, template, and dataset/legal gates are unresolved. Do not relabel planning docs as a completed paper. |
| Submission readiness | **BLOCKED** | Checklist in `LAW AID_IEEE_SUBMISSION_READINESS_CHECKLIST.md`. | Conference/template, validated bibliography, author details/consent, results, ethics, data statement, and final PDF checks remain. |

## Retrieval implementation findings

- **E1 — TECHNICALLY PREPARED:** `evaluation/run_research_experiment.py` implements BM25 with `k1=1.5`, `b=0.75`, lowercased Unicode `\w+` tokens, document-level scoring over stored Chroma texts, and parent-section collapse by each section’s best document score. It is a BM25 baseline, not the production lexical fallback.
- **E2 — TECHNICALLY PREPARED:** one sanitized complaint query; strict research retrieval calls `nomic-embed-text:latest` through Ollama and checks collection model identifier, dimension, and digest. The config targets the existing 536-document research collection, which is not approved for experiments.
- **E3 — TECHNICALLY PREPARED:** two deterministic query variants at most: sanitized complaint and rule-based offence-term query when a controlled expression matches. No LLM generates queries. Section fusion is the project’s diminishing-weight unique-query RRF, default `k=60`, plus `0.1 × best similarity`; it is not plain textbook RRF. The no-bonus config cancels the built-in bonus in the runner.
- **E4 — TECHNICALLY PREPARED:** active hybrid retrieval combines explicit-section/title heuristics, dense retrieval, and keyword fallback when fewer than `top_k` candidates are present. It is not BM25+dense. Config then applies the same section-level RRF implementation and similarity bonus. Because E4 is one query variant, its post-retrieval RRF is not a multi-query fusion comparison.
- No cross-encoder is active. Generation is disabled in the research runner. Strict Ollama mode fails instead of embedding fallback. Existing configs use top-k 20, but final scored cutoffs are Recall@5/10/20, MRR, and nDCG@10.

## Step 4 exploratory execution update

An isolated Chroma copy named `lawaid_step4_exploratory_v1` was created at `evaluation/data/chroma_lawaid_step4_exploratory_v1`. It contains 536 exported records, 358 sections, and 768-dimensional stored vectors. The snapshot record-content SHA-256 is `eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e`; the original source count/content hash matched after export and after E1.

E1 BM25 completed all eight queries with top 20 section results. Single-pass local latency mean/median were 143.298/145.601 ms; these are not throughput claims. E2/E3/E4 completed 0/8 query cases because the local Ollama model-list request timed out. Stored index metadata records the expected Nomic digest, but the current service digest could not be checked. Query-time embedding, RRF, and hybrid candidate-source timings are N/A. Cross-method ranking overlap is N/A. No gold-dependent metric was computed.

The snapshot includes unverified enrichment: the phrase “Schedule I” appears in all 536 document texts, “punishment” in 474, and “penalty” in 9; `bailable` and `cognizable` metadata keys appear in all 536 records. This is not an approved statutory-only benchmark corpus. Full outputs and hashes are in `evaluation/results/lawaid_e1_e4_exploratory/`. Official benchmark status remains BLOCKED.

## Existing artifacts and what they establish

Latest E2/E3/E4 run artifacts are dated 2026-12-30 and cite the one-record fixture `dense_smoke_illustrative.jsonl` (SHA-256 `5a6c259298ec6bdeee745d0672725b136d10b67d7ceba81e9765f6659f2118bf`). They report measured smoke retrieval latency, `n_scored=0`, and `N/A_no_adjudicated_gold`. These support only an illustrative path/connectivity smoke check, not accuracy or a benchmark. Earlier offline runs describe `offline_deterministic_baseline`; older dense was unavailable and hybrid fell back to lexical. A one-case “live” report also records lexical fallback and failed provider analysis. None is a valid E1–E4 result table.

## Files and worktree

The actionable approval tracker is `LAW AID_HUMAN_APPROVAL_TRACKER.csv`. This task adds the readiness, ablation, reproducibility, and submission checklist documents; a separate experiment preparation README/plan and synthetic-tested preflight; and a protected exploratory snapshot/output bundle. The original source corpus, v1/v2 packets, production Chroma, and research Chroma remain unchanged. No Git commit or push was made.

## Step 4H score-provenance correction

Step 4F E4 is classified `E4_SCORE_PROVENANCE_INVALID_SUPERSEDED` for semantic
interpretation. The historical files remain unchanged. A research-only
source-aware correction and synthetic tests are prepared. The corrected live
E4 run remains pending local Ollama verification. Saved-candidate replay is
conditional sensitivity analysis, not a new retrieval run. See
`STEP4H_CORRECTED_E4_SCORE_VALIDATION.md` and `STEP4H_PREVIOUS_E4_STATUS.md`.
E1–E3 were not rerun. Official benchmark and Step 5 ablations remain **BLOCKED**.
