import pytest

from evaluation.experiments.lawaid_e1_e4.step4f_channels import collect_channels, fuse_channels


def doc(identifier, section, method, distance):
    return {'id': identifier, 'section': section, 'title': f'Section {section}',
            'retrieval_method': method, 'distance': distance}


class Collection:
    def get(self, **kwargs):
        return {'ids': ['t'], 'metadatas': [{'section': 2, 'title': 'Theft.'}]}


def test_channels_and_fusion():
    calls = []
    def dense(query, depth):
        calls.append('dense')
        return [doc('d1', 1, 'semantic_vector_search', .8), doc('d2', 2, 'semantic_vector_search', .9)]
    def keywords(collection, query, top_k, seen_ids):
        calls.append('keyword')
        return [doc('k', 2, 'keyword_fallback_search', .2)]
    channels, attempts = collect_channels('theft', 60, Collection(), dense, keywords)
    assert calls == ['dense', 'keyword']
    assert attempts['title_lookup_count'] == 1
    assert all(channels.values())
    rows = fuse_channels(channels)
    assert [r['section_id'] for r in rows] == ['2', '1']
    assert rows[0]['candidate_sources'] == ['canonical_title', 'dense', 'keyword']
    assert len({r['section_id'] for r in rows}) == len(rows)
    assert rows[0]['final_score'] == round(rows[0]['weighted_rrf'] + rows[0]['similarity_bonus'], 6)
    assert fuse_channels(channels, bonus_weight=0)[0]['similarity_bonus'] == 0


def test_empty_lexical_channels_are_recorded():
    channels, attempts = collect_channels('plain complaint', 60, Collection(),
        lambda q, k: [doc('d', 1, 'semantic_vector_search', .5)], lambda *a, **kw: [])
    assert channels['canonical_title'] == channels['keyword'] == []
    assert attempts['canonical_title'] == 'invoked_no_matching_terms'
    assert fuse_channels(channels)[0]['candidate_sources'] == ['dense']


def test_dense_failure_and_missing_channel_stop():
    with pytest.raises(RuntimeError):
        collect_channels('theft', 60, Collection(), lambda *a: [])
    with pytest.raises(ValueError):
        fuse_channels({'dense': []})


def test_keyword_failure_is_not_silent():
    class Broken:
        def get(self, **kwargs):
            raise ValueError('synthetic failure')
    def swallowed(collection, query, **kwargs):
        try:
            collection.get()
        except ValueError:
            return []
    with pytest.raises(RuntimeError, match='Keyword'):
        collect_channels('plain', 60, Broken(),
            lambda *a: [doc('d', 1, 'semantic_vector_search', .5)], swallowed)
