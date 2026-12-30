# Step 2D — Retrieval Impact Assessment

## `penalty` field specifically

The `penalty` key is not read by `ai/rag/parser/build_documents.py`. That builder uses `text`, `title`, `chapter`, and the separate `offence`, `punishment`, `cognizable`, `bailable`, and `court` fields to construct each document’s text/metadata. The explicit parser-derived `penalty` string is absent from constructed `documents.json` text and metadata. The research index builder filters those built documents and sends each document’s `text` to explicit Nomic embedding; it does not read the `penalty` key. Query-time E1–E4 configurations and retrieval code do not filter or rank by `penalty`. Production `build_embeddings.py` likewise embeds `documents.json` `text`, not the `penalty` key. Therefore the 302 blank-vs-derived `penalty` differences do not directly affect the current built E1–E4 research index or production index through this field.

## Separate, material issue: enriched `punishment` field

`build_documents.py` does include the distinct enriched `punishment` field in `Schedule I Classification` document text. This text flows into the research Chroma document/embedding input, the production `documents.json`/embedding path, and lexical/hybrid document scans over stored documents. That field is not the parser’s `penalty` field. Its generation/provenance was not established in this audit. It may affect retrieval and the context returned to the model. The penalty audit does not validate it.

Research E1–E4 use the same isolated research corpus path in their configuration family. E1’s lexical/BM25-labelled path and hybrid lexical/title search operate on stored document text; E2/E3/E4 dense query embeddings rank the document embeddings built from that text, with E3/E4 adding their configured query/RRF behavior. No experiment was run. Before reporting benchmark results, the team needs a controlled decision about retaining, independently validating, or excluding the separate enriched `punishment` classification text, and must document the selected corpus/input version. No change is implemented here.

Production retrieval was inspected separately: `ai/rag/embedding/build_embeddings.py` reads `documents.json`, batches its `text` values to Ollama, and upserts those text values and metadata. The production collection was not opened.
