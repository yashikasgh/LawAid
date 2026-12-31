from types import SimpleNamespace

import pytest

from evaluation.experiments.lawaid_e1_e4 import run_step4h_corrected_e4 as runner
from evaluation.experiments.lawaid_e1_e4.step4f_channels import CHANNELS
from evaluation.experiments.lawaid_e1_e4.step4h_scores import checked_unit_vector, fuse_source_aware


def test_integer_and_string_sections_merge():
    dense = [{'id': 'd', 'section': 12, 'distance': .8}]
    keyword = [{'id': 'k', 'section': ' 12 ', 'distance': .12}]
    rows = fuse_source_aware(dict(zip(CHANNELS, (dense, [], keyword))))
    assert len(rows) == 1
    row = rows[0]
    assert row['section_id'] == '12'
    assert row['dense_distance'] == .8
    assert row['similarity_bonus'] == pytest.approx(.06)
    assert row['final_score'] == round(row['weighted_rrf'] + .06, 6)


def test_lexical_only_and_dense_only_scores():
    dense = [{'id': 'd', 'section': 1, 'distance': .4}]
    keyword = [{'id': 'k', 'section': 2, 'distance': .12}]
    rows = {r['section_id']: r for r in fuse_source_aware(dict(zip(CHANNELS, (dense, [], keyword))))}
    assert rows['1']['best_similarity'] == pytest.approx(.8)
    assert rows['1']['similarity_bonus'] == pytest.approx(.08)
    assert rows['2']['dense_distance'] is None
    assert rows['2']['best_similarity'] is None
    assert rows['2']['similarity_bonus'] == 0
    for row in rows.values():
        assert row['final_score'] == round(row['weighted_rrf'] + row['similarity_bonus'], 6)


@pytest.mark.parametrize('vector', [[1], [float('nan'), 0], [float('inf'), 0], [0, 0], [2, 0]])
def test_invalid_vectors(vector):
    with pytest.raises(ValueError):
        checked_unit_vector(vector, 2)


def test_snapshot_path_is_pinned(tmp_path):
    snapshot = tmp_path / 'evaluation/data/chroma_lawaid_step4_exploratory_v1'
    snapshot.mkdir(parents=True)
    production = tmp_path / 'production'
    research = tmp_path / 'research'
    name = 'lawaid_step4_exploratory_v1'
    assert runner.validate_snapshot_path(snapshot, tmp_path, production, research, name) == snapshot.resolve()
    for path, collection in ((production, name), (snapshot, 'lawaid')):
        with pytest.raises((ValueError, FileNotFoundError)):
            runner.validate_snapshot_path(path, tmp_path, production, research, collection)
    with pytest.raises(ValueError):
        runner.validate_snapshot_path(snapshot, tmp_path, production, snapshot, name)


def test_real_retrieval_call_path_captures_exact_vector(monkeypatch, tmp_path):
    import chromadb
    from ai.rag.retrieval import retrieve_bns

    vector = [1.0] + [0.0] * (runner.base.DIMENSION - 1)
    queries = []

    class Local:
        def list(self):
            return SimpleNamespace(models=[SimpleNamespace(model=runner.base.MODEL, digest=runner.base.DIGEST)])

        def embed(self, **kwargs):
            assert kwargs['model'] == runner.base.MODEL
            return {'embeddings': [vector]}

    class Collection:
        metadata = {'embedding_model_identifier': runner.base.MODEL,
                    'embedding_model_digest': runner.base.DIGEST,
                    'embedding_dimension': runner.base.DIMENSION}

        def query(self, **kwargs):
            queries.append(kwargs['query_embeddings'][0])
            return {'ids': [['d']], 'documents': [['text']], 'metadatas': [[{'section': '1'}]],
                    'distances': [[.4]]}

    collection = Collection()
    fake_db = SimpleNamespace(get_collection=lambda **kwargs: collection)
    monkeypatch.setattr(chromadb, 'PersistentClient', lambda **kwargs: fake_db)
    monkeypatch.setattr(retrieve_bns, 'sanitize_text', lambda text: {'sanitized_text': text})
    checked = runner.CheckedEmbeddingClient(Local())
    rows = runner.checked_dense_search('illustrative query', 1, collection, checked, checked.local, tmp_path)
    assert rows[0]['distance'] == .4
    assert len(queries) == 2 and all(q is checked.last_vector for q in queries)
    assert checked.last_vector is vector


def test_missing_capture_fails_closed(monkeypatch, tmp_path):
    from evaluation import research_retrieval

    monkeypatch.setattr(research_retrieval, 'retrieve_research', lambda *args, **kwargs: [])
    checked = runner.CheckedEmbeddingClient(None)
    checked.last_vector = [1.0]
    with pytest.raises(RuntimeError, match='did not capture'):
        runner.checked_dense_search('query', 1, None, checked, None, tmp_path)
