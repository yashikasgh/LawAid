import pytest

from evaluation.experiments.lawaid_e1_e4.run_step4i_scoring_ablation import group_pool, score_pool, overlap


def doc(channel, rank, section, distance=None):
    return {'channel': channel, 'document_rank': rank, 'section_id': str(section),
            'section_heading': str(section), 'channel_distance': distance,
            'dense_distance': distance if channel == 'dense' else None}


def test_standard_and_rank_ordered_weighted_rrf():
    pool = group_pool([doc('dense', 1, 1, .8), doc('dense', 2, 2, .9),
                       doc('keyword', 1, 2, .12), doc('keyword', 2, 1, .12)])
    b = {r['section_id']: r for r in score_pool(pool, 'B')}
    c = {r['section_id']: r for r in score_pool(pool, 'C')}
    assert b['1']['rrf_total'] == pytest.approx(1 / 61 + 1 / 62)
    assert c['1']['rrf_total'] == pytest.approx(1 / 61 + .5 / 62)
    assert c['2']['rrf_components']['keyword'] == pytest.approx(1 / 61)
    assert all(r['similarity_bonus'] == 0 for r in b.values())
    assert all(r['similarity_bonus'] == 0 for r in c.values())


def test_bonus_uses_only_measured_dense_distance():
    pool = group_pool([doc('dense', 1, 1, .8), doc('keyword', 1, 1, .12),
                       doc('keyword', 2, 2, .12)])
    rows = {r['section_id']: r for r in score_pool(pool, 'D')}
    assert rows['1']['dense_distance'] == .8
    assert rows['1']['similarity_bonus'] == pytest.approx(.06)
    assert rows['2']['dense_similarity'] is None
    assert rows['2']['similarity_bonus'] == 0
    for row in rows.values():
        assert row['final_score'] == round(row['rrf_total'] + row['similarity_bonus'], 6)


def test_duplicate_sections_keep_original_best_document_rank():
    pool = group_pool([doc('dense', 1, 1, .8), doc('dense', 2, 1, .7),
                       doc('dense', 3, 2, .9), doc('keyword', 1, 2, .12)])
    assert pool['1']['channel_ranks']['dense'] == 1
    assert pool['1']['dense_distance'] == .7
    assert pool['2']['channel_ranks']['dense'] == 3
    for method in ('B', 'C', 'D'):
        assert len(score_pool(pool, method)) == 2


@pytest.mark.parametrize('distance', [None, float('nan'), float('inf'), -.1])
def test_invalid_dense_distance_rejected(distance):
    with pytest.raises(ValueError):
        group_pool([doc('dense', 1, 1, distance)])


def test_overlap_uses_unique_section_ids():
    left = [{'section_id': '1'}, {'section_id': '2'}]
    right = [{'section_id': '2'}, {'section_id': '3'}]
    assert overlap(left, right, 2) == {'shared': 1, 'jaccard': 1 / 3}
