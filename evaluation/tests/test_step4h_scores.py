import math

import pytest

from evaluation.experiments.lawaid_e1_e4.step4f_channels import CHANNELS
from evaluation.experiments.lawaid_e1_e4.step4h_scores import checked_unit_vector, fuse_source_aware


def doc(section, distance, suffix=''):
    return {'id': f'{section}{suffix}', 'section': str(section), 'title': f'Section {section}',
            'distance': distance}


def channels(dense=(), title=(), keyword=()):
    return dict(zip(CHANNELS, (list(dense), list(title), list(keyword))))


def indexed(data, **kwargs):
    return {r['section_id']: r for r in fuse_source_aware(data, **kwargs)}


def test_source_specific_distances_and_bonus():
    rows = indexed(channels([doc(1, .8), doc(2, .4)], [doc(4, .05)],
                            [doc(1, .12, 'k'), doc(3, .12)]))
    assert rows['1']['dense_distance'] == .8
    assert rows['1']['best_similarity'] == pytest.approx(.6)
    assert rows['1']['similarity_bonus'] == pytest.approx(.06)
    assert rows['1']['candidate_sources'] == ['dense', 'keyword']
    assert rows['1']['channel_ranks'] == {'dense': 1, 'keyword': 1}
    assert rows['2']['dense_distance'] == .4
    assert rows['2']['similarity_bonus'] == pytest.approx(.08)
    for key in ('3', '4'):
        assert rows[key]['dense_distance'] is None
        assert rows[key]['best_distance'] is None
        assert rows[key]['best_similarity'] is None
        assert rows[key]['similarity_bonus'] == 0


def test_weighted_rrf_and_duplicate_section():
    row = indexed(channels([doc(1, .8), doc(1, .7, 'b')],
                           [doc(2, .05), doc(1, .05, 't')], [doc(1, .12)]))['1']
    assert row['dense_distance'] == .7
    assert row['channel_ranks'] == {'dense': 1, 'canonical_title': 2, 'keyword': 1}
    assert row['standard_rrf'] == pytest.approx(2 / 61 + 1 / 62)
    assert row['weighted_rrf'] == pytest.approx(1 / 61 + .5 / 61 + .25 / 62)
    assert row['final_score'] == round(row['weighted_rrf'] + .065, 6)


def test_empty_channels_and_unique_top20():
    rows = fuse_source_aware(channels([doc(i, .5) for i in range(30)],
                                      keyword=[doc(1, .12, 'k')]))
    assert len({r['section_id'] for r in rows[:20]}) == 20
    assert fuse_source_aware(channels()) == []


def test_no_bonus_and_stable_ties():
    rows = fuse_source_aware(channels([doc(1, .8), doc(2, .4)]), bonus_weight=0)
    assert [r['section_id'] for r in rows] == ['1', '2']
    assert all(r['final_score'] == round(r['weighted_rrf'], 6) for r in rows)


@pytest.mark.parametrize('distance', [None, math.nan, math.inf, -.1])
def test_invalid_dense_distance_fails(distance):
    with pytest.raises(ValueError):
        fuse_source_aware(channels([doc(1, distance)]))


def test_missing_lexical_distance_is_not_imputed():
    item = doc(1, None)
    row = fuse_source_aware(channels(keyword=[item]))[0]
    assert row['best_similarity'] is None
    assert row['similarity_bonus'] == 0


def test_unit_vector_assumption():
    assert checked_unit_vector([1., 0.], 2) == 1
    for vector in ([1.], [2., 0.], [math.nan, 0.]):
        with pytest.raises(ValueError):
            checked_unit_vector(vector, 2)
