# BNS Corpus Reproducibility — Step 2B

Audit date: 2026-12-30 UTC. This report describes read-only checks; no data or index was rebuilt.

## Current local outputs

- `ai/rag/data/raw/bns_raw.pdf`: 896,392 bytes; SHA-256 `ff92dcc72778944011807644b6033b1140ddbe6d7e9f82ac32fd419dae03aa86`.
- `ai/rag/data/processed/bns_sections.json`: 358 rows; SHA-256 `c0f9be5aced444744eb9fce583d88d62627bbf2ae6c11ce7ee94e97f7e6059c3`.
- `ai/rag/data/processed/bns_sections_enriched.json`: 358 rows; SHA-256 `7ed4733180adca2b8e374a25f2321212e4cfb4df6b7024e33d20f2a167f09137`.
- `ai/rag/data/processed/documents.json`: 553 total rows (536 BNS, 17 BNSS); SHA-256 `1c566a73361f7f09baba8a920ae27140e462191502e781dcad205c2dc2372799`.

The 6 base fields (`section_id`, `number`, `title`, `chapter`, `text`, `penalty`) in the enriched file exactly match the matching rows in `bns_sections.json`. That comparison does not validate either file against an official statute.

## Processing chain observed in source

1. `ai/rag/parser/build_bns_dataset.py` defines `SOURCE_URL` ending in `a202345.pdf`. If the local raw PDF exists, its downloader skips network access. Otherwise it downloads to `ai/rag/data/raw/bns_raw.pdf`.
2. PyMuPDF extracts page text. The parser locates “ARRANGEMENT OF SECTIONS,” extracts numbered titles, anchors section bodies by number/title, removes isolated numeric lines and chapter headers, then derives a penalty string with a regex. `validate()` may write or delete `ai/rag/data/logs/bns_review.txt`; `main()` writes `bns_sections.json`.
3. `ai/rag/parser/build_documents.py` reads `bns_sections_enriched.json`, formats one or more BNS chunks per section from schedule fields, and adds BNSS rows. It writes `documents.json`. This script is not a safe verification command because its normal entry point writes the repository output.
4. `evaluation/build_research_index.py` filters BNS rows from `documents.json`, calls Ollama `embed(model="nomic-embed-text:latest", ...)`, checks 768 dimensions, creates the separate research Chroma collection with `embedding_function=None`, supplies explicit embeddings, and refuses to overwrite an existing collection.

## Reproducibility result

**Not reproduced.** The active Python interpreter could read JSON but importing `build_bns_dataset.py` failed with `ModuleNotFoundError: No module named 'fitz'` (PyMuPDF). No dependency was installed and no pipeline was run in place. The local raw PDF was not downloaded again or replaced. No isolated output directory was created because the parser import dependency was absent.

## Index read-only inspection

The research SQLite file was opened with SQLite `mode=ro`; no Chroma client was opened. The collection row reports dimension 768; collection metadata records 536 indexed docs, 358 sections, model `nomic-embed-text:latest`, digest `0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f`, and build time `2026-12-30T10:07:31.111241+00:00`. The separate build artifact records all 536 stored vectors passed a 768-dimension check. This confirms the technical index build record and collection metadata, not legal accuracy of source text.

## Provenance and risks

- No source-code writer for `bns_sections_enriched.json` was found. Git first records the file as added in commit `5756ff0` on 2026-07-30; that does not identify the author of the enrichment or how it was generated.
- The local raw PDF metadata lists Microsoft Word 2021 / Lenovo. Metadata is not a provenance chain or proof of official origin.
- The source URL configured in code is the no-hyphen spelling; India Code search exposes a hyphenated candidate. Direct retrieval and redirect checks did not settle the active record link or byte identity.
- No remote PDF checksum, page count, or byte size is available.
- The parser’s heuristic section anchors and penalty regex are not proof that all subsections, provisos, exceptions, illustrations, punctuation, and cross-references survived correctly.
- The audit did not re-embed documents and did not touch either production or research collection.

## Reproduction path after environment repair

In an isolated checkout or disposable workspace, provision the repository-pinned dependencies including PyMuPDF; obtain the exact official PDF URL from the live India Code record; record retrieval timestamp, page count, size, and SHA-256; preserve the raw source as immutable; run the parser with output paths redirected to a separate temp directory (including review log); then compare all 358 identifiers, titles, and full text against the pinned official edition. Enrichment must be regenerated from a documented source/script before the enriched JSON and `documents.json` can be called reproducible. Do not run `build_documents.py`’s current write path against the existing corpus during verification.
