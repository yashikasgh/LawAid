from __future__ import annotations

from pathlib import Path
from typing import Any

import chromadb
import ollama

from evaluation.build_research_index import COLLECTION_NAME, EMBEDDING_DIMENSION, EMBEDDING_MODEL


def retrieve_research(
    query: str,
    *,
    top_k: int,
    retrieval_mode: str,
    db_path: str | Path,
    collection_name: str = COLLECTION_NAME,
    embedding_model: str = EMBEDDING_MODEL,
    expected_dimension: int = EMBEDDING_DIMENSION,
    ollama_client: Any | None = None,
) -> list[dict]:
    """Search only a provenance-matched research collection using explicit Ollama query vectors."""
    from ai.rag.retrieval.retrieve_bns import DB_PATH as PRODUCTION_DB_PATH
    if Path(db_path).resolve() == Path(PRODUCTION_DB_PATH).resolve():
        raise ValueError("Research retrieval refuses the production Chroma database path")
    if embedding_model != EMBEDDING_MODEL:
        raise ValueError(f"Research index is pinned to {EMBEDDING_MODEL}; received {embedding_model}")
    client = chromadb.PersistentClient(path=str(db_path))
    collection = client.get_collection(name=collection_name, embedding_function=None)
    metadata = collection.metadata or {}
    if metadata.get("embedding_model_identifier") != embedding_model:
        raise RuntimeError("Research collection embedding model identifier does not match query model")
    if int(metadata.get("embedding_dimension", -1)) != expected_dimension:
        raise RuntimeError("Research collection dimension metadata does not match expected query dimension")
    saved_digest = metadata.get("embedding_model_digest")
    if not saved_digest or saved_digest == "unavailable":
        raise RuntimeError("Research collection has no pinned Ollama model digest")

    ollama_client = ollama_client or ollama.Client(host="http://127.0.0.1:11434", timeout=60.0)
    try:
        listed = ollama_client.list()
        models = getattr(listed, "models", []) or []
        current = next((m for m in models if getattr(m, "model", None) == embedding_model), None)
    except Exception as exc:
        raise RuntimeError("Ollama model verification failed; research retrieval will not fall back to Chroma embeddings") from exc
    if current is None:
        raise RuntimeError(f"Required Ollama model {embedding_model} is not available")
    current_digest = getattr(current, "digest", None)
    if current_digest != saved_digest:
        raise RuntimeError("Ollama model digest differs from the research collection document-embedding digest")

    from ai.rag.retrieval import retrieve_bns
    results = retrieve_bns.retrieve(
        query=query,
        top_k=top_k,
        db_path=str(db_path),
        collection_name=collection_name,
        retrieval_mode=retrieval_mode,
        embedding_model=embedding_model,
        require_ollama_embeddings=True,
        expected_embedding_dimension=expected_dimension,
    )
    diagnostics = retrieve_bns.get_last_retrieval_diagnostics()
    diagnostics["embedding_model_digest"] = current_digest
    retrieve_bns._LAST_RETRIEVAL_DIAGNOSTICS = diagnostics
    return results
