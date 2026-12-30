# Benchmark preparation and experiment comparability

## Current data state

The new source intake contains 15 public-court-source records: 11 provisional cases packeted for blinded annotation and 4 held/special-review cases excluded from the packets. No gold labels, annotation submissions, adjudications, or splits exist. Source metadata is preserved in a separate local mapping; it was not independently re-fetched in this task. See `PILOT_ANNOTATION_READINESS.md`.

## E1–E4 comparability

E1–E4 configs point to the isolated research collection and share a runner supporting Recall@5/10/20, MRR, and nDCG@10 with parent BNS section string matching. The runner treats labels as eligible only after adjudication and refuses records marked `locked_test`. No pilot record has been evaluated, and no accuracy claim follows from annotation packet generation.

| Experiment | Retrieval path | Query transform | Method difference |
|---|---|---|---|
| E1 | BM25 over research collection documents, collapsed to parent sections | One sanitized narrative | Lexical baseline. |
| E2 | Dense retrieval through configured Ollama Nomic research path | One sanitized narrative | Single-query dense baseline. |
| E3 | Dense retrieval for complaint and deterministic controlled-offence variant, section-level RRF | Rule-based offence phrase expansion | Multiple-query exposure and RRF. |
| E4 | Hybrid exact/title and keyword paths plus dense retrieval, section-level RRF | One sanitized narrative | Additional heuristic paths; not pure dense retrieval. |

The same frozen, adjudicated development dataset must be passed to E1–E4 with identical bytes and checksum. Test cases remain blocked from routine experiment runs. No split is assigned now.

## Annotation constraints

Reviewers must not see source mappings, source-recorded BNS sections, or retrieval predictions before submitting. Only a human legal adjudicator may finalize gold labels. Source references are not treated as authoritative complaint labels. Group connected petitions under the same FIR as one source case. The validator and comparison tool do not invent, choose, or repair labels.
