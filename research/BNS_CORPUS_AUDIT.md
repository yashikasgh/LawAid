# BNS corpus audit

Audit time (UTC): 2026-12-30T10:37:34.578612+00:00

## Scope and source

- Research collection: `lawaid_research_nomic_v1` at `C:\Users\rajse\Desktop\LawAid\evaluation\data\chroma_lawaid_research_nomic_v1` (read-only audit).
- Collection records: 536; distinct indexed sections: 358.
- Expected BNS records from `documents.json` filtered by `metadata.act == BNS`: 536; canonical structured section rows: 358.
- Source URL in `build_bns_dataset.py`: https://www.indiacode.nic.in/bitstream/123456789/20062/1/a202345.pdf.
- Source identity recorded by the project: Bharatiya Nyaya Sanhita, 2023 (the parser points to an India Code PDF named for Act 45 of 2023). The repository does not record an official edition/revision identifier beyond that, nor a retrieval date.
- `build_bns_dataset.py` documents parsing the local `bns_raw.pdf` into `bns_sections.json`. `build_documents.py` reads `bns_sections_enriched.json` and writes the mixed BNS/BNSS `documents.json`; this audit filtered BNS rows only.
- Transformations checked: research documents exactly equal the BNS rows in `documents.json`; their legal-text block is compared after whitespace normalization against the enriched section text with the `STATEMENT OF OBJECTS AND REASONS` suffix removed, matching the local build transformation. No legal wording was changed by this audit.
- No active source-code writer for `bns_sections_enriched.json` was found. Its enrichment derivation and retrieval date are not established. File-system mtime is recorded as file metadata only, not asserted as retrieval date.
- Local file sizes and SHA-256 checksums:
  - `ai\rag\data\processed\bns_sections_enriched.json`: 586711 bytes; SHA-256 `7ed4733180adca2b8e374a25f2321212e4cfb4df6b7024e33d20f2a167f09137`
  - `ai\rag\data\processed\documents.json`: 1261390 bytes; SHA-256 `1c566a73361f7f09baba8a920ae27140e462191502e781dcad205c2dc2372799`
  - `ai\rag\data\raw\bns_raw.pdf`: 896392 bytes; SHA-256 `ff92dcc72778944011807644b6033b1140ddbe6d7e9f82ac32fd419dae03aa86`
- Local PDF metadata (which does not establish retrieval date or authenticity): {"format": "PDF 1.7", "title": "", "author": "Lenovo", "subject": "", "keywords": "", "creator": "Microsoft® Word 2021", "producer": "Microsoft® Word 2021", "creationDate": "D:20251107124518+05'30'", "modDate": "D:20251107124518+05'30'", "trapped": "", "encryption": null}

## Record-level checks

Every research collection record was compared with the corresponding BNS row in `documents.json` for exact text and metadata. Section number/title were checked against `bns_sections_enriched.json`; the legal-text block was whitespace-normalized and compared with the local enriched section text after the transformation implemented by `build_documents.py` (truncating any statement-of-objects suffix). No record was repaired during this audit.

Total detected finding count: **0**.

| Check | Finding count |
|---|---:|
| `missing_ids` | 0 |
| `unexpected_ids` | 0 |
| `duplicate_expected_ids` | 0 |
| `duplicate_index_ids` | 0 |
| `text_mismatches_vs_documents_json` | 0 |
| `metadata_mismatches_vs_documents_json` | 0 |
| `malformed_records` | 0 |
| `unknown_sections` | 0 |
| `title_mismatches_vs_enriched_source` | 0 |
| `source_legal_text_mismatches` | 0 |
| `duplicate_full_text_groups` | 0 |
| `missing_source_sections` | 0 |
| `extra_index_sections` | 0 |

## Findings and caveats

- Any nonzero finding is listed with record IDs in the JSON report; inspect it before using the index for a benchmark.
- Exact equality with local processed files verifies index-copy integrity, not independent legal correctness of the processed corpus.
- The project contains an India Code source URL and a local BNS PDF. This audit did not fetch an external copy or assert that the local file is the currently published authoritative edition.
- No correction or reindexing was performed; the existing research and production collections remain untouched.
