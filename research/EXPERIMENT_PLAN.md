# Experiment plan

## Questions and design
RQ1 measures retrieval Recall@5/10/20, MRR, and nDCG@10 for adjudicated, nonempty gold sets. RQ2 compares BM25, dense, and multi-query fusion with the same corpus and cases. RQ3 measures entity-level privacy precision/recall/F1 and leakage using synthetic ground-truth spans.

Experiments are retrieval-only by default. `evaluation/configs/e1_bm25.json` is an independent research BM25 baseline over the same Chroma corpus. E2 uses the existing dense endpoint and records whether Ollama embeddings or the collection embedding function actually ran. E3 uses deterministic complaint plus extracted-offence query variants and the existing RRF implementation. E4 is the production hybrid mode (exact/title plus dense) and is not equivalent to BM25+dense. E5 is blocked because there is no cross-encoder. A config change should alter one independent variable at a time; use paired cases and bootstrap resampling for comparisons after adjudicated data exists.

## Reproduction

```powershell
python -m evaluation.run_research_experiment --config evaluation/configs/e1_bm25.json --dataset evaluation/datasets/development/dev.jsonl
python -m evaluation.run_research_experiment --config evaluation/configs/e2_dense.json --dataset evaluation/datasets/development/dev.jsonl
python -m evaluation.run_research_experiment --config evaluation/configs/e3_multiquery_rrf.json --dataset evaluation/datasets/development/dev.jsonl
python -m evaluation.run_research_experiment --config evaluation/configs/e4_hybrid_rrf.json --dataset evaluation/datasets/development/dev.jsonl
```

The runner refuses generation-enabled configs. It logs config/dataset hashes, commit, case IDs, ranks, backend diagnostics, and latency; complaint text is excluded. Empty/unadjudicated datasets produce N/A retrieval aggregates. Active Chroma data and its embedding backend must be available. `e5_cross_encoder.json` must fail closed.

## Baselines and outputs
Compare E1 BM25, E2 dense, E3 deterministic multi-query + RRF, and E4 existing hybrid. Keep the older 30-case pilot separate pending leakage review. Report per-case and aggregate retrieval results, category counts, latency p50/p95, and N/A reasons. Do not combine retrieval relevance with final LLM classification metrics.
