# LawAid implementation audit (source-level)

Audit scope: active Python code, configuration, tests, and runtime wiring. Project reports and README claims were not treated as implementation evidence. Paths are repository-relative. This audit reflects the checked-in working tree on the date of this inspection; deployment behavior can differ with environment variables, installed models, and services.

## Confirmed implementation

| Area | Evidence and behavior | Research status |
|---|---|---|
| API authentication/RBAC | `backend/app/core/deps.py:get_current_user` accepts bearer/cookie JWT, decodes it, loads the user; `require_role` compares `User.role`. `backend/app/routers/police.py` protects police routes; lawyer routes use `require_role("lawyer")`; citizen complaint creation permits citizen/police in `backend/app/routers/complaints.py`. | Implemented route-level role checks. Object ownership/isolation still needs endpoint-by-endpoint verification. |
| Dense retrieval | `ai/rag/retrieval/retrieve_bns.py:retrieve` calls Ollama `embed` and then Chroma `collection.query(query_embeddings=...)`; if unavailable or incompatible it tries `query_texts`, which delegates to the collection embedding function. | Dense path exists; exact active model/index parity is environment-dependent. Fallback must be logged before calling a result “nomic dense.” |
| Sparse/lexical retrieval | `_keyword_fallback_search` in `retrieve_bns.py` scores corpus text with token/keyword overlap. `retrieval_mode="lexical"` selects it. | Lexical baseline exists; this is not BM25. |
| Hybrid | `retrieve(..., retrieval_mode="hybrid")` combines exact section metadata lookup, canonical title matches, and vector candidates. | Active production hybrid is not a clean BM25+dense experiment. |
| Query variants | `ai/rag/retrieval/query_generator.py` provides LLM-backed generation and deterministic fallback. `ai/rag/pipeline.py:run_pipeline` defaults `use_deterministic_queries=True`; deterministic generation is local. The LLM path is optional. | Multi-query capability exists; the default RAG path uses deterministic queries, not necessarily LLM-generated queries. |
| RRF | `rerank_section_candidates` in `ai/rag/retrieval/reranker.py` aggregates per-query best ranks by section, using diminishing weights for up to four query contributions and adding `0.1 * best_similarity`. `run_pipeline` invokes it when `use_rrf=True`. | Implemented, but it is a custom weighted section-level variant, not plain textbook RRF. |
| Similarity bonus | `reranker.py:rerank_section_candidates` includes the 0.1 best-similarity addition. | Implemented as part of current RRF. |
| Candidate/context counts | `run_pipeline` defaults retrieval Top-K 20 and rerank Top-K 15. The normal path dynamically packs candidates with `pack_candidates_by_section`; a fixed `analysis_candidate_limit` slices the list when explicitly set. | “Top-7 always passed to LLM” is not established by the active default; 7 is a caller-supplied test/override, not this function’s default. |
| Cross-encoder | No cross-encoder class or invocation found in active retrieval/pipeline source. `reranker.py` is deterministic RRF logic. | Not implemented. |
| LLM providers | `MultiProviderLLMFailoverClient` builds Groq `openai/gpt-oss-120b`, optional Gemini configured/default identifier, Groq `openai/gpt-oss-20b`, optional OpenRouter configured/default identifier, and Ollama only when configured and no cloud chain exists. `generate` routes and records traces. | Provider failover exists, but actual provider/key/network availability is runtime-specific. |
| Privacy before main RAG calls | `run_pipeline` calls `sanitize_text` before NER, query generation, and legal analysis. `retrieve` independently sanitizes each query before embedding/search. Police statement extraction sanitizes the statement before prompt interpolation (`backend/app/routers/police.py:extract_statement`). | Main paths inspected are gated. Every external call site still requires regression review when new providers/routes are added. |
| OCR and uploads | `backend/app/routers/fir.py` extraction uses PyMuPDF for text PDFs and RapidOCR for scanned PDFs/images; endpoint handlers accept uploaded files and check/extract their content. | Implemented for current supported formats; OCR quality/limits remain unmeasured. |
| Audio transcription | `backend/app/routers/police.py:transcribe_statement` accepts text or `.txt`; other file types raise HTTP 501. | Not implemented. |
| SHA-256 | `backend/app/services/fir_auth.py:hash_document` hashes raw bytes. `verify_fir` compares current byte hash to a stored registry record. | Raw-byte integrity comparison exists; this is not PKI signing and no canonicalization is shown. |
| Dataset/evaluation | `evaluation/ground_truth.json` is the existing pilot; `evaluation/run_evaluation.py` supports separate offline deterministic and live modes; `evaluation/run_ablations.py` runs hybrid/dense/lexical/exact with RRF off/on. | Pilot is not an independently reviewed holdout. Offline output is not live-provider evidence. |

## Contradictions and research weaknesses

- Reported BM25 claims conflict with the active lexical scorer: no BM25 implementation/dependency is used by `retrieve_bns.py`.
- Reported cross-encoder reranking is unsupported by active code; RRF is the reranker.
- “Top-7” is not the pipeline default; normal context selection is dynamic. Tests may explicitly set a 7-candidate limit.
- The configured Ollama embedding model and Chroma collection embedding function can diverge. `retrieve` falls back to `query_texts` after Ollama failure/dimension mismatch, so the backend must be observed in run diagnostics.
- The production “hybrid” mode includes exact-section and canonical-title heuristics; it is not equivalent to a controlled sparse+dense hybrid.
- Historical project-report metrics are not independently reproduced by this audit. The existing 30-case file is a pilot, and any prior exposure to it by development/tuning invalidates a claim that it is a locked test set.
- `en_core_web_sm`, Ollama, provider keys/network, and SMTP delivery are external environment dependencies. Their presence in code/config does not prove a usable deployment.
- Existing failure analyses can report absent expected retrieval sections, but exact prompt-context membership is only knowable where prompt payloads were persisted. Avoid attributing a failure to context truncation without that evidence.

## Recommended research fixes

1. Add a separate, explicitly named BM25 baseline using the same Chroma documents and sanitized query text; do not relabel keyword overlap as BM25.
2. Record the actual embedding execution backend and model/index dimensions per run; fail or mark unavailable on mismatch instead of silently calling a fallback “dense.”
3. Add config-driven retrieval-only runs, immutable config snapshots, dataset/version/commit metadata, per-case ranks and timings, and paired comparisons.
4. Keep generation disabled in retrieval experiments. Maintain independent privacy fixtures and report both deterministic identifier rules and optional probabilistic name-NER coverage.
5. Treat the 30 cases as pilot data until provenance, annotation review, and leakage checks are complete. Do not auto-split or add labels.
6. Keep signing, canonicalization, audio STT, and cross-encoder claims explicitly deferred unless a separately tested implementation is added.
