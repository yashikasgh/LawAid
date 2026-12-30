# Step 2F — Retrieval Corpus Policy

## Observed inputs

`ai/rag/parser/build_documents.py` creates BNS document text from section number/title/chapter, the statutory `text`, and separate `offence`, `punishment`, `cognizable`, `bailable`, and `court` values under a “Schedule I Classification” label. It does not read the separate parser-derived `penalty` key. `evaluation/build_research_index.py` embeds each constructed `documents.json` text into the isolated research collection. Production `ai/rag/embedding/build_embeddings.py` embeds `documents.json` text into the production collection, which was not accessed in this audit.

- **E1 BM25:** `evaluation/run_research_experiment.py::_bm25` tokenizes the research Chroma documents’ stored text and scores it. Thus Schedule I `Punishment:` text can affect lexical term frequency and ranking.
- **E2 dense:** embeds the stored document text; punishment text contributes to document vectors and can affect similarity/ranking.
- **E3:** uses the same dense document corpus with deterministic multi-query and RRF. Punishment text still contributes to document vectors/ranking.
- **E4:** uses exact/title heuristics plus dense retrieval and RRF; it is not BM25+dense. Punishment text contributes to dense document vectors and may appear in document text returned by lexical fallback.
- Research E1–E4 configs point to `evaluation/data/chroma_lawaid_research_nomic_v1` and `lawaid_research_nomic_v1`. Their research runner sets generation disabled; these runs do not pass a context to an LLM. Application retrieval can return document text containing the labelled Schedule I summary to downstream context.

## Provenance and legal limit

There are 465 rows in local `schedule1.json`. All 287 non-empty `punishment` field groups in `bns_sections_enriched.json` match the corresponding Schedule I parser rows exactly after removing clause prefixes; 71 BNS sections are blank and have no corresponding local schedule row. `build_schedule1.py` extracts table columns from local `bnss_schedule1.pdf` and applies layout/repair heuristics. The enriched file has no identified writer or merge script, so the field-to-schedule transfer mechanism is not documented. The local BNSS PDF’s first page explicitly says Schedule I’s second and third columns are not intended as the definition of, or punishment prescribed for, a BNS offence, but merely indicate the substance of the section. Therefore exact local Schedule I correspondence does not establish that the field is a complete/verbatim BNS punishment provision. The row-by-row classification is **UNRESOLVED** for legal accuracy; see `BNS_STEP2F_PUNISHMENT_FIELD_PROVENANCE.csv`.

## Recommendation for the future E1–E4 freeze

Recommend **Policy A for the primary comparable run: statutory text only**. Keep the statutory text as the indexed/ranked document content, and preserve Schedule I classification as separately labelled metadata for analysis outside the primary retrieval text. If later tested, use Policy B only as a separately versioned secondary condition applied identically to all four methods. Do not use Policy C as the primary corpus because the summaries have no documented merge provenance, are not the BNS statutory text, and can change lexical/dense signals in ways that confound retrieval comparisons.

This is a recommendation only. No corpus or embedding change was made. The currently built research collection still contains Schedule I text, so existing runs over it must be labelled with that corpus version/policy; they are not Policy A experiments. Freeze E1–E4 only after deciding on one shared dataset version, corpus checksum, metadata policy, cutoffs, and labels.
