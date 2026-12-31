# Step 2G — Statutory-Only Corpus Policy

## Recommended primary representation

Use a versioned, statutory-text-only candidate for the primary benchmark. Each searchable record should contain a stable section ID, section number, statutory heading, chapter information, and body text. Keep section/subsection/clause markers with the body. Record the edition, source checksum, source page, and section-level comparison status as provenance fields.

Keep the following outside primary searchable text: BNSS First Schedule offence classifications and `punishment` summaries; parser-derived `penalty`; `offence`, `cognizable`, `bailable`, and `court` enrichment; AI explanations or predictions. Preserve such material only as separately labelled metadata if a future, separately versioned secondary condition is approved. Do not restore the 302 blank `penalty` values.

The generated candidate in `evaluation/data/bns_statutory_only_candidate/` contains 339 rows. It excludes 19 section rows whose automated Gazette body comparison remains unresolved. It is still a research candidate: 339 automated or targeted visual matches are not a qualified legal certification, and no section has been independently approved by a legal reviewer.

## Retrieval implications

The current E1–E4 configurations still point at the existing research Chroma collection, which was built from `documents.json` and includes “Schedule I Classification” text. They do not use the new candidate and were not changed or run in Step 2G.

- **E1 BM25:** the research runner tokenizes the complete stored Chroma document text. Existing Schedule I summaries can change term frequency and ranking.
- **E2 dense:** the backend queries existing collection vectors. The summaries were part of the stored document text and therefore affect vectors.
- **E3 multi-query + RRF:** uses the E2 corpus/collection with additional deterministic query variants and RRF. It does not build a different document corpus.
- **E4 hybrid + RRF:** uses the backend's exact-section and title/keyword paths plus dense retrieval, then section-level RRF. It is not a BM25+dense fusion. Existing document text can still affect dense similarity and returned context.

All four future conditions must be rebuilt from one frozen candidate checksum and use identical section IDs, source records, metrics, and cutoffs. If enrichment is evaluated, create a second named corpus condition and apply it to all four methods. No current retrieval configuration, vector, or Chroma collection was altered.

## Limits

The candidate corpus is based on the existing local section records after comparison with the official-source PDFs. It does not make the 2025 consolidated copy current law through 2026, resolve the 19 excluded Gazette text differences, or substitute for qualified legal review.
