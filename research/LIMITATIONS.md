# Limitations

- Existing evaluation/ground_truth.json has 30 pilot cases with prior evaluation history and is not established as an independent test set.
- No additional legally reviewed labels are supplied by this infrastructure.
- Retrieval depends on the local Chroma collection. Ollama failure or embedding-dimension mismatch can route queries through the collection embedding function; identify this from diagnostics before attributing results to a model.
- The current production lexical method is a keyword fallback, not BM25. Research BM25 is separate and dependency-free.
- Production hybrid includes exact-section and canonical-title lookup. E4 therefore is not a pure dense+sparse comparison.
- E3's additional query is a deterministic extracted-offence term query, not an LLM-generated multi-query set.
- No cross-encoder runs in the active system. Audio transcription returns 501. PDF integrity hashes raw bytes only and is not a PKI signature or canonicalized representation.
- Name redaction depends on optional spaCy NER and is probabilistic; regex identifier scrubbing does not prove all names are removed. Model availability and language coverage are deployment dependencies.
- No claims of legal correctness, deployment reliability, representative coverage, or annotation agreement follow from infrastructure tests.
