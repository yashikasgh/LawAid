import pytest

from evaluation.experiments.lawaid_e1_e4.run_step4i_scoring_ablation import group_pool
from evaluation.experiments.lawaid_e1_e4.run_step4j_bonus_sensitivity import (
    independent_components, kendall_common, rank_weight,
)


def test_dense_only_bonus_and_fixed_rrf():
    raw = [
        {'channel': 'dense', 'document_rank': 1, 'section_id': '1', 'section_heading': 'A',
         'dense_distance': .8, 'channel_distance': .8},
        {'channel': 'keyword', 'document_rank': 1, 'section_id': '1', 'section_heading': 'A',
         'dense_distance': None, 'channel_distance': .12},
        {'channel': 'keyword', 'document_rank': 2, 'section_id': '2', 'section_heading': 'B',
         'dense_distance': None, 'channel_distance': .12},
    ]
    pool = group_pool(raw)
    zero = {r['section_id']: r for r in rank_weight(pool, 0.)}
    high = {r['section_id']: r for r in rank_weight(pool, .2)}
    assert high['1']['weighted_rrf'] == zero['1']['weighted_rrf']
    assert high['1']['similarity_bonus'] == pytest.approx(.12)
    assert high['2']['dense_similarity'] is None
    assert high['2']['similarity_bonus'] == 0
    for sid, row in high.items():
        d, rrf, bonus, score = independent_components(raw, sid, .2)
        assert row['dense_distance'] == d
        assert row['weighted_rrf'] == pytest.approx(rrf)
        assert row['similarity_bonus'] == pytest.approx(bonus)
        assert row['final_score'] == score


def test_kendall_shared_ordinal_ranks():
    a = [{'section_id': x} for x in 'abc']
    b = [{'section_id': x} for x in 'cba']
    assert kendall_common(a, a) == (3, 1)
    assert kendall_common(a, b) == (3, -1)
    assert kendall_common(a, [{'section_id': 'a'}]) == (1, None)
