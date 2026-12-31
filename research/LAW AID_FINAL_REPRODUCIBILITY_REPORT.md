# LawAid final reproducibility report

Assessment date: 2026-12-30. This is a readiness inventory, not a reproducibility claim for benchmark findings. No benchmark E1–E4 or ablation was run for this report.

## Verified identifiers and artifact status

| Artifact | Recorded value | Verification/status |
|---|---|---|
| Step 2G candidate | 339 records; 19 excluded; SHA-256 `5cf89033a2ec0d2d02148ed62f0b7803a377e440d5559bc9334331330ba8eefb` | Candidate manifest says provisional, not corpus-approved; 0 qualified legal approvals. |
| Existing research index | Collection `lawaid_research_nomic_v1`; 536 docs / 358 sections / 768 dimensions | Recorded by `evaluation/results/research_index_build.json`; do not treat as approved corpus. |
| Index embedding | `nomic-embed-text:latest`; digest `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f` | Recorded in index metadata/build report. This report did not call Ollama or re-query collection. |
| Indexed source files | `bns_sections_enriched.json` SHA-256 `7ed4733180adca2b8e374a25f2321212e4cfb4df6b7024e33d20f2a167f09137`; `documents.json` SHA-256 `1c566a73361f7f09baba8a920ae27140e462191502e781dcad205c2dc2372799` | Recorded in index build report. Enriched-file writer/provenance is not established. |
| Source edition evidence | India Code PDF labelled 2025-10-06 and original Gazette are listed in candidate manifest | Does not establish complete law in force on 2026-12-30. Amendment/commencement review remains incomplete. |
| Pilot packet | Both v2 files SHA-256 `d8e61e59632e8cef14a5979a7dab13064a9484fe2e6f898495057a9145ef816a` | Verified matching hash, eight IDs, identical content, blank labels. No sharing approval. |
| Dataset | 8 judgment-derived complaint-time narratives; original FIRs not separately obtained | No labels/adjudication; `split=NOT_CREATED`; privacy HOLD. |
| Smoke fixture | SHA-256 `5a6c259298ec6bdeee745d0672725b136d10b67d7ceba81e9765f6659f2118bf` | One illustrative record; not benchmark data. |
| Experiment configs | E1 BM25, E2 dense, E3 multi-query weighted RRF+bonus, E4 hybrid+weighted RRF+bonus | Existing configs point at unapproved 536-document research collection. Configs are not a corpus freeze or execution evidence. |
| Code revision | Candidate manifest records parser commit `a6297d9c4b3187b298bb620b5a0b24729b1f097d` and a historical repository HEAD | No single current experiment commit is pinned; future runs must capture exact code commit and dirty worktree state. |

## Reproduction blockers

1. No approved statutory edition/registry; 19 unresolved Gazette comparisons; incomplete amendment/commencement check.
2. No approved, provenance-complete statutory-only experiment collection. Existing research collection includes filtered enriched documents of uncertain enrichment provenance.
3. No case-wise privacy/legal/institutional approvals or controlled reviewer-access confirmation.
4. No two independent annotations, adjudication, approved relevance policy, or frozen query set.
5. No E1 benchmark run and no legitimate E1–E4 scored run. Current E2–E4 files are illustrative smoke outputs; old offline and live diagnostics are not valid benchmark results.
6. No manuscript bibliography file, verified reference list, selected IEEE template, author metadata/consent, or final paper source.

## Conditions for a future reproducible run

Archive immutable source/corpus hashes, approved statutory edition and exclusions, parser and build script versions, embedding model identifier plus digest, embedding dimension, index metadata and timestamp, experiment code commit and worktree status, config file hashes, frozen query/annotation hashes, relevant-label rule, raw per-case rankings, output hashes, runtime version/package lock, Ollama version/model availability, machine/runtime details, and metric implementation version. Record all outputs under a new run-ID directory; never overwrite prior output. Preserve strict `generation_enabled=false` for retrieval experiments. Do not report a number where the runner marks gold as unavailable.

## Tests run for preparation

Using the system `pytest` with `ai/venv/Lib/site-packages` on `PYTHONPATH` (the project venv itself does not contain pytest):

```text
python -m pytest evaluation/tests -q                         80 passed
python -m pytest evaluation/experiments/lawaid_e1_e4/test_preflight.py -q  5 passed
python -m pytest ai/security/tests -q                        18 passed
python -m pytest ai/rag/retrieval/tests -q                   60 passed, 8 subtests passed
ai\venv\Scripts\python.exe -m compileall -q evaluation      passed
```

The pending local gate manifest was checked with `python -m evaluation.experiments.lawaid_e1_e4.preflight evaluation/experiments/lawaid_e1_e4/current_gate_status.json`: **BLOCKED**, 15 blockers, `retrieval_executed=false`, `database_opened=false`. The nonzero exit is expected. Synthetic preflight tests do not constitute real approvals. A test pass does not resolve legal/privacy gates.

## Step 4 exploratory snapshot and run

The Step 4 run created a new collection `lawaid_step4_exploratory_v1` at `evaluation/data/chroma_lawaid_step4_exploratory_v1`. The canonical record-content digest was `eb062068ccf279b05ae1659f3c7ab0b18649dea8876dbb8e5e3278afbc7cee0e` before export, after export, and after E1. Source and target each contain 536 records / 358 sections with 768-dimensional stored vectors. Export used stored embeddings; it did not call the embedding model. The Chroma distance configuration is `l2` (squared L2), so raw distances are not represented as cosine similarity.

E1 completed 8/8 queries and 8/8 top-20 section outputs. Single-pass E1 latency was mean 143.298 ms and median 145.601 ms (range 118.217–169.723 ms). No cold-start timing was isolated. E2/E3/E4 made zero retrieval calls because a local Ollama model-list timeout prevented verifying the current model digest. The index metadata still records the digest listed earlier in this report; that does not verify the live service. Query embedding timing is N/A. E3 query variants were generated locally (12 variants total across eight cases); no dense runs occurred. Cross-method overlap and E4 candidate-source counts are N/A.

The copied text contains the phrase “Schedule I” in 536/536 records, the word “punishment” in 474, and “penalty” in 9. Every record’s metadata contains `bailable` and `cognizable` keys. This confirms that the existing copy is not a clean statutory-only corpus; derivation remains unverified. This evidence is descriptive and does not resolve the legal corpus gate.

The copy and output directories were ACL-protected for the current user, SYSTEM, and Administrators. Query variants and full snapshot records are local protected artifacts. No external API was called. The Step 4 result manifest and per-file SHA-256 values are in `evaluation/results/lawaid_e1_e4_exploratory/exploratory_experiment_manifest.json`. The official benchmark output directory and current blocked-gate manifest remain unchanged.
