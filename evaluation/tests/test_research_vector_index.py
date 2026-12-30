import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import chromadb
import pytest

from evaluation.build_research_index import COLLECTION_NAME, build_research_index
from evaluation.research_retrieval import retrieve_research
import ai.rag.retrieval.retrieve_bns as production_retrieval


class FakeOllama:
    def __init__(self, dimension=768, fail=False):
        self.dimension = dimension
        self.fail = fail
        self.calls = []

    def list(self):
        return SimpleNamespace(models=[SimpleNamespace(model="nomic-embed-text:latest", digest="sha256-test-digest")])

    def embed(self, model, input):
        self.calls.append((model, input))
        if self.fail:
            raise ConnectionError("synthetic missing Ollama")
        texts = input if isinstance(input, list) else [input]
        vector = [0.0] * self.dimension
        if vector:
            vector[0] = 1.0
        return {"embeddings": [vector.copy() for _ in texts]}


def make_sources(tmp_path: Path):
    documents = [{"id": "bns_303", "text": "BNS section 303 illustrative theft text", "metadata": {
        "id": "bns_303", "act": "BNS", "act_name": "Bharatiya Nyaya Sanhita (BNS), 2023",
        "section": 303, "clause": "", "title": "Theft.", "chapter": "CHAPTER XVII",
        "bailable": "No", "cognizable": "Yes"
    }}, {"id": "bnss_1", "text": "excluded procedural section", "metadata": {"id": "bnss_1", "act": "BNSS", "section": 1, "title": "Excluded"}}]
    docs_path = tmp_path / "documents.json"
    bns_path = tmp_path / "bns_sections_enriched.json"
    pdf_path = tmp_path / "bns_raw.pdf"
    docs_path.write_text(json.dumps(documents), encoding="utf-8")
    bns_path.write_text(json.dumps([{"number": 303}]), encoding="utf-8")
    pdf_path.write_bytes(b"synthetic fixture source")
    return docs_path, bns_path, pdf_path


def test_collection_creation_insertion_dimension_and_metadata(tmp_path):
    docs, sections, pdf = make_sources(tmp_path)
    db_path = tmp_path / "research_chroma"
    model = FakeOllama()
    report = build_research_index(db_path=db_path, documents_path=docs, bns_sections_path=sections,
                                  raw_pdf_path=pdf, production_db_path=tmp_path / "production", ollama_client=model)
    collection = chromadb.PersistentClient(path=str(db_path)).get_collection(COLLECTION_NAME, embedding_function=None)
    assert report["indexed_documents"] == 1
    assert report["indexed_sections"] == 1
    assert collection.count() == 1
    assert len(collection.get(include=["embeddings"])["embeddings"][0]) == 768
    assert collection.metadata["embedding_model_identifier"] == "nomic-embed-text:latest"
    assert collection.metadata["embedding_model_digest"] == "sha256-test-digest"
    assert collection.get(ids=["bns_303"], include=["metadatas"])["metadatas"][0]["title"] == "Theft."
    assert collection._embedding_function is None
    assert model.calls[0][0] == "nomic-embed-text:latest"


def test_query_embedding_and_retrieval_use_explicit_same_model(tmp_path):
    docs, sections, pdf = make_sources(tmp_path)
    db_path = tmp_path / "research_chroma"
    model = FakeOllama()
    build_research_index(db_path=db_path, documents_path=docs, bns_sections_path=sections,
                         raw_pdf_path=pdf, production_db_path=tmp_path / "production", ollama_client=model)
    with patch.object(production_retrieval.OLLAMA_EMBED_CLIENT, "embed", side_effect=model.embed):
        rows = retrieve_research("illustrative theft complaint", top_k=3, retrieval_mode="dense",
                                 db_path=db_path, ollama_client=model)
    assert rows and rows[0]["section"] == 303
    assert model.calls[-1][0] == "nomic-embed-text:latest"
    assert production_retrieval.get_last_retrieval_diagnostics()["vector_status"] == "ollama_embeddings_active"
    assert production_retrieval.get_last_retrieval_diagnostics()["query_embedding_dimension"] == 768


def test_missing_ollama_fails_before_collection_creation(tmp_path):
    docs, sections, pdf = make_sources(tmp_path)
    db_path = tmp_path / "research_chroma"
    with pytest.raises(RuntimeError, match="no fallback"):
        build_research_index(db_path=db_path, documents_path=docs, bns_sections_path=sections,
                             raw_pdf_path=pdf, production_db_path=tmp_path / "production", ollama_client=FakeOllama(fail=True))
    assert not db_path.exists()


def test_incorrect_document_embedding_dimension_fails_before_creation(tmp_path):
    docs, sections, pdf = make_sources(tmp_path)
    db_path = tmp_path / "research_chroma"
    with pytest.raises(ValueError, match="expected 768"):
        build_research_index(db_path=db_path, documents_path=docs, bns_sections_path=sections,
                             raw_pdf_path=pdf, production_db_path=tmp_path / "production", ollama_client=FakeOllama(dimension=384))
    assert not db_path.exists()


def test_production_path_is_rejected_without_mutation(tmp_path):
    docs, sections, pdf = make_sources(tmp_path)
    production = tmp_path / "production"
    production.mkdir()
    before = sorted(p.name for p in production.iterdir())
    with pytest.raises(ValueError, match="differ from the production"):
        build_research_index(db_path=production, documents_path=docs, bns_sections_path=sections,
                             raw_pdf_path=pdf, production_db_path=production, ollama_client=FakeOllama())
    assert sorted(p.name for p in production.iterdir()) == before


def test_research_retrieval_rejects_production_path(tmp_path):
    from ai.rag.retrieval.retrieve_bns import DB_PATH
    with pytest.raises(ValueError, match="production Chroma"):
        retrieve_research("illustrative", top_k=1, retrieval_mode="dense", db_path=DB_PATH, ollama_client=FakeOllama())

def test_query_embedding_service_failure_is_fail_closed(tmp_path):
    docs, sections, pdf = make_sources(tmp_path)
    db_path = tmp_path / "research_chroma"
    build_research_index(db_path=db_path, documents_path=docs, bns_sections_path=sections,
                         raw_pdf_path=pdf, production_db_path=tmp_path / "production", ollama_client=FakeOllama())
    with patch.object(production_retrieval.OLLAMA_EMBED_CLIENT, "embed", side_effect=ConnectionError("offline")):
        with pytest.raises(RuntimeError, match="fallback is disabled"):
            retrieve_research("illustrative query", top_k=2, retrieval_mode="dense", db_path=db_path, ollama_client=FakeOllama())
    assert production_retrieval.get_last_retrieval_diagnostics()["vector_status"] == "ollama_embedding_unavailable"


def test_query_embedding_wrong_dimension_is_fail_closed(tmp_path):
    docs, sections, pdf = make_sources(tmp_path)
    db_path = tmp_path / "research_chroma"
    build_research_index(db_path=db_path, documents_path=docs, bns_sections_path=sections,
                         raw_pdf_path=pdf, production_db_path=tmp_path / "production", ollama_client=FakeOllama())
    with patch.object(production_retrieval.OLLAMA_EMBED_CLIENT, "embed", return_value={"embeddings": [[0.0] * 384]}):
        with pytest.raises(RuntimeError, match="fallback is disabled"):
            retrieve_research("illustrative query", top_k=2, retrieval_mode="dense", db_path=db_path, ollama_client=FakeOllama())
    diag = production_retrieval.get_last_retrieval_diagnostics()
    assert diag["query_embedding_dimension"] == 384
    assert diag["vector_status"] == "ollama_embedding_unavailable"
