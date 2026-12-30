import json
from pathlib import Path

import pytest

import evaluation.run_research_experiment as experiment
import ai.rag.retrieval.retrieve_bns as retrieval_backend
import evaluation.research_retrieval as research_retrieval


@pytest.mark.parametrize("config_name", ["e2_dense.json", "e3_multiquery_rrf.json", "e4_hybrid_rrf.json"])
def test_research_configs_run_control_flow_with_mocked_embedding_backend(tmp_path, monkeypatch, config_name):
    monkeypatch.setattr(experiment, "ROOT", tmp_path)
    data = tmp_path / "illustrative.jsonl"
    data.write_text(json.dumps({
        "case_id": "MOCK-ONLY", "complaint_text": "Synthetic illustrative theft complaint.",
        "primary_category": "illustrative", "gold_bns_sections": [], "annotation_status": "illustrative"
    }) + "\n", encoding="utf-8")
    cfg_path = Path(__file__).parents[1] / "configs" / config_name
    config = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
    # Keep logs/config provenance under the test temp directory.
    local_cfg = tmp_path / config_name
    local_cfg.write_text(json.dumps(config), encoding="utf-8")

    calls = []
    def fake_retrieve(query, **kwargs):
        calls.append((query, kwargs.get("top_k"), kwargs.get("retrieval_mode")))
        retrieval_backend._LAST_RETRIEVAL_DIAGNOSTICS = {"vector_status": "ollama_embeddings_active", "query_embedding_dimension": 768}
        return [{"id": "doc-1", "section": "999", "title": "synthetic fixture", "distance": 0.2, "rank": 1}]
    monkeypatch.setattr(research_retrieval, "retrieve_research", fake_retrieve)

    result = experiment.run(local_cfg, data, tmp_path / "out")
    artifact = json.loads(Path(result["artifact"]).read_text(encoding="utf-8"))
    assert calls
    assert artifact["cases"][0]["retrieval_status"] == "measured"
    assert artifact["aggregate"]["n_scored"] == 0  # no gold labels in a control-flow test
    assert Path(result["case_csv"]).exists()

