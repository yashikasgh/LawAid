# Step 2G — Retrieval Pipeline Readiness

## Observed code/config path

| Experiment | Document construction and ranking | Collection / vectors | RRF and extra scoring | Readiness for statutory-only candidate |
|---|---|---|---|---|
| E1 | `run_research_experiment.py::_bm25` loads Chroma `documents` and `metadatas`, tokenizes all document text, computes dependency-free BM25, then collapses to parent BNS section. | `lawaid_research_nomic_v1`; BM25 uses its stored text. | None (`reranking_method=none`, `similarity_bonus_weight=0`). | Not ready: existing stored text includes enrichment; config has no corpus checksum binding.
| E2 | One sanitized complaint query to the backend's dense mode. | Same named research collection; stored vector representations are from existing indexed documents. | None. | Not ready: candidate has not been indexed; config's `dataset_version` is pending.
| E3 | Sanitized complaint plus deterministic offence-term query variant when a controlled term is found. Both query variants use the same backend/collection. | Same collection and document vectors as E2. | Section RRF, `rrf_k=60`, top 20, and configured 0.1 similarity bonus. | Not ready: candidate has not been indexed; results would use existing enriched vectors.
| E4 | Backend hybrid mode: explicit section exact lookup, title/offence-term paths, dense retrieval; lexical fallback can fill missing results. | Same research collection for dense path and document text. | Section RRF, `rrf_k=60`, top 20, and configured 0.1 similarity bonus. It is not BM25+dense fusion. | Not ready: same existing enriched collection; a separate candidate index and a corpus checksum pin are required.

The exact configs are `evaluation/configs/e1_bm25.json`, `e2_dense.json`, `e3_multiquery_rrf.json`, and `e4_hybrid_rrf.json`. All select `evaluation/data/chroma_lawaid_research_nomic_v1` / `lawaid_research_nomic_v1`. E1 gets full stored text directly; E2–E4 use the configured retrieval backend. Generation is disabled in the research runner. No external LLM call is involved in those retrieval experiments.

## Corpus text provenance in current code

`build_documents.py` includes `text`, title/chapter, and separate offence/Schedule I metadata in document text. `evaluation/build_research_index.py` embeds those constructed texts into the isolated collection. The research candidate is not passed to those builders by the existing E1–E4 configs. As a result, current collection retrieval can be influenced by unverified `punishment` metadata; `penalty` is not used by document construction.

## Gate before experiments

1. Qualified legal reviewer resolves or rejects the 19 excluded sections.
2. Legal/privacy owner accepts the edition and corpus policy.
3. Rebuild a separate research collection from the candidate checksum; do not touch production or the existing research collection.
4. Set an explicit corpus version/checksum in all E1–E4 configs and verify identical section IDs/cutoffs.
5. Only then run E1–E4. No experiments were run for Step 2G.
