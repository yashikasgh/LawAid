# Dense retrieval readiness and isolated research index

**Status: ready for controlled retrieval experiments on the isolated research collection.** E2/E3/E4 smoke runs succeeded using the same Ollama model and explicit query embeddings. No benchmark accuracy is claimed because the smoke fixture has no gold labels. The production Chroma database was not modified; its collection count remained 536 after the build.

## Canonical BNS source and provenance

The indexing build filters `metadata.act == "BNS"` from `ai/rag/data/processed/documents.json`, preserving each document ID, full embedding text, and its metadata. This canonical index input contains 553 total documents (BNS and BNSS), of which **536 BNS document rows cover 358 distinct BNS sections**. Rows are split by clause in the build output, so document count and section count differ.

`ai/rag/parser/build_documents.py` reads `bns_sections_enriched.json`, generates BNS documents, then adds BNSS sections. The research index filters only BNS rows. `ai/rag/parser/build_bns_dataset.py` identifies the India Code BNS PDF URL and parses a local PDF to `bns_sections.json`. **No active source-code writer for `bns_sections_enriched.json` was found.** The source PDF and statutory URL are recorded, but the enrichment/curation provenance of that processed file is not established by current code; this remains a dataset provenance limitation.

Checksums:

- `bns_sections_enriched.json`: `7ed4733180adca2b8e374a25f2321212e4cfb4df6b7024e33d20f2a167f09137`
- `documents.json` (full input file; BNS rows filtered at index build): `1c566a73361f7f09baba8a920ae27140e462191502e781dcad205c2dc2372799`
- `bns_raw.pdf`: `ff92dcc72778944011807644b6033b1140ddbe6d7e9f82ac32fd419dae03aa86`

## Isolated collection

- Collection: `lawaid_research_nomic_v1`
- Persistent path: `evaluation/data/chroma_lawaid_research_nomic_v1`
- Model: `nomic-embed-text:latest`
- Ollama-reported model digest: `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`
- Embedding dimension: **768**
- Indexed vectors: **536**, with every stored vector checked at dimension 768
- Indexed distinct BNS sections: **358**
- Collection metadata includes the model ID/digest, dimension, source/version notes, checksums, creation timestamp, and document/section counts.
- The collection is created with `embedding_function=None`. Research queries use explicit `ollama.embed` vectors and `query_embeddings`; there is no Chroma ONNX or `query_texts` fallback.

The build report is [research_index_build.json](/C:/Users/rajse/Desktop/LawAid/evaluation/results/research_index_build.json), with a readable [Markdown copy](/C:/Users/rajse/Desktop/LawAid/evaluation/results/research_index_build.md). The persistent index directory is ignored by Git so its local database files are not committed.

## E2/E3/E4 smoke results

Input: one clearly marked illustrative synthetic complaint in `evaluation/tests/fixtures/dense_smoke_illustrative.jsonl`. It has no BNS labels and is not part of the benchmark dataset.

All three run artifacts report `retrieval_status: measured`, `vector_status: ollama_embeddings_active`, model `nomic-embed-text:latest`, query dimension 768, and the same digest as the index. E3 made two separately embedded queries before RRF. The runs returned candidate sections, but those rankings are only smoke evidence and do not establish relevance or accuracy. Recall@k, MRR, and nDCG correctly remain N/A.

- [E2 JSON](/C:/Users/rajse/Desktop/LawAid/evaluation/results/20261230T102344804428Z_E2-dense.json) · [CSV](/C:/Users/rajse/Desktop/LawAid/evaluation/results/20261230T102344804428Z_E2-dense.csv)
- [E3 JSON](/C:/Users/rajse/Desktop/LawAid/evaluation/results/20261230T102347806133Z_E3-multiquery-rrf.json) · [CSV](/C:/Users/rajse/Desktop/LawAid/evaluation/results/20261230T102347806133Z_E3-multiquery-rrf.csv)
- [E4 JSON](/C:/Users/rajse/Desktop/LawAid/evaluation/results/20261230T102350680142Z_E4-hybrid-rrf.json) · [CSV](/C:/Users/rajse/Desktop/LawAid/evaluation/results/20261230T102350680142Z_E4-hybrid-rrf.csv)

The E2/E3/E4 configs now point to this research path/collection, pin `nomic-embed-text:latest`, require Ollama embeddings, and expect dimension 768. Runtime retrieval verifies the collection metadata and Ollama model digest before searching. The default production configuration remains unchanged.

## Safety and validation behavior

The research builder embeds the full corpus before creating the collection, checks every returned vector, refuses an existing research collection rather than overwriting it, and rejects the production path. Retrieval checks the index model/digest/dimension and fails closed if Ollama is unavailable, the query vector dimension is wrong, or Chroma rejects the explicit vector. Production retrieval keeps its existing default behavior unless strict research options are supplied.

Tests cover creation, insertion, metadata preservation, query embedding/retrieval, missing Ollama, bad dimensions, and production-path isolation. The builder report confirms `production_collection_touched: false`; an additional post-build read confirmed the production `lawaid` count remained 536.

## Commands

Run these from the repository root. The build command refuses to overwrite an existing research collection; do not rerun it against the same path unless you intentionally choose a new research directory and collection procedure.

```powershell
ollama serve
ollama list
ollama show nomic-embed-text:latest
```

If the model is missing:

```powershell
ollama pull nomic-embed-text:latest
```

Build the separate index once:

```powershell
venv\Scripts\python.exe -m evaluation.build_research_index
```

Run illustrative smoke checks:

```powershell
venv\Scripts\python.exe -m evaluation.run_research_experiment --config evaluation/configs/e2_dense.json --dataset evaluation/tests/fixtures/dense_smoke_illustrative.jsonl
venv\Scripts\python.exe -m evaluation.run_research_experiment --config evaluation/configs/e3_multiquery_rrf.json --dataset evaluation/tests/fixtures/dense_smoke_illustrative.jsonl
venv\Scripts\python.exe -m evaluation.run_research_experiment --config evaluation/configs/e4_hybrid_rrf.json --dataset evaluation/tests/fixtures/dense_smoke_illustrative.jsonl
```

For benchmark work, use only reviewed datasets in `evaluation/datasets/development/` and retain a separate locked test partition. The current smoke fixture must not be used to report benchmark metrics.


