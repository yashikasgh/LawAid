# Benchmark preparation and experiment comparability

## Dataset status

The source search found zero eligible, traceable complaint/judgment cases in the inspected repository. `candidate_cases.jsonl`, `development.jsonl`, and `locked_test.jsonl` are empty. The existing 30-case pilot is not promoted because per-case source provenance and independent legal annotation records are absent. No gold labels or category distribution are claimed. The target remains 45 development and 155 locked-test cases; see `DATASET_COLLECTION_REPORT.md` and `ANNOTATION_PROGRESS.md`.

## E1–E4 comparability

E1–E4 configs point to the isolated `evaluation/data/chroma_lawaid_research_nomic_v1` / `lawaid_research_nomic_v1` collection. The runner accepts the same JSONL dataset path per invocation and computes Recall@5/10/20, MRR, and nDCG@10 with parent BNS section string matching. It treats gold labels as eligible only after adjudication. There are no eligible benchmark narratives, so prior illustrative smoke runs are not benchmark evidence.

| Experiment | Retrieval path | Query transform | Method difference |
|---|---|---|---|
| E1 | BM25 over research collection documents, collapsed to parent sections | One sanitized narrative | Lexical baseline. |
| E2 | Dense retrieval through configured Ollama Nomic research path | One sanitized narrative | Single-query dense baseline. |
| E3 | Dense retrieval for complaint and deterministic controlled-offence query variant, section-level RRF | Rule-based offence phrase expansion | Multiple query exposure and RRF. |
| E4 | Hybrid exact/title and keyword candidate paths plus dense retrieval, section-level RRF | One sanitized narrative | Additional heuristic paths; not pure dense retrieval. |

Common configuration: `top_k=20`, metric cutoffs 5/10/20, nDCG@10, section-level matching. The same frozen dataset checksum must be verified for every future run. E1 is configured to use the research collection, not production. Retrieval candidate behavior differs by method as described above. No production retrieval code or Chroma collection was changed for this preparation.

## Split and annotation protocol

After traceable cases are sourced, use two independent reviewers who are blinded to E1–E4 outputs, then a legal adjudicator for disagreements. Group by original source case and family before assigning development/test. The planned seed is `20261230`; use a deterministic group shuffle only after provenance and near-duplicate review. Keep test narratives/labels access-controlled and outside routine experiment inputs until the protocol is frozen. Details: `ANNOTATION_WORKFLOW.md`.

## Corpus verification limit

The research-index audit found zero differences against local processed files across 536 records and 358 sections. That is internal consistency, not independent legal verification. See `BNS_SOURCE_PROVENANCE.md` for official source identification, local checksums, and unresolved comparison/provenance issues.
