"""Step 4J: deterministic, offline scoring sensitivity over saved candidates."""
from __future__ import annotations

import itertools
import json
import math
import statistics
from datetime import datetime, timezone

from evaluation.experiments.lawaid_e1_e4.run_step4i_scoring_ablation import (
    H, RESULTS, H_MANIFEST_SHA, CASES, group_pool, score_pool, sha, jsonl,
    pool_hash, write_json, write_jsonl, write_csv, overlap,
)

I = RESULTS / 'step4i_scoring_ablation_20261231T000201596580Z'
I_MANIFEST_SHA = 'c3caa58522e5be7b7df2d5fd32a1aa441c905014fc87ca81544e63f0e3037345'
WEIGHTS = (0., .025, .05, .075, .1, .15, .2)


def rank_weight(sections, weight):
    # Reuse the full-precision, fixed weighted RRF component from Step 4I.
    fixed = {r['section_id']: r for r in score_pool(sections, 'C')}
    rows = []
    for sid, sec in sections.items():
        base = fixed[sid]
        d = sec['dense_distance']
        similarity = None if d is None else max(0., 1. - d / 2.)
        bonus = 0. if similarity is None else weight * similarity
        rows.append({**sec, 'bonus_weight': weight, 'weighted_rrf': base['rrf_total'],
                     'dense_similarity': similarity, 'similarity_bonus': bonus,
                     'final_score': round(base['rrf_total'] + bonus, 6)})
    # Stable insertion order matches the original dense-then-keyword traversal.
    rows.sort(key=lambda r: r['final_score'], reverse=True)
    return [{**r, 'rank': i} for i, r in enumerate(rows, 1)]


def independent_components(raw, sid, weight):
    """Recompute directly from document rows, independently of section grouping/scoring."""
    best = {}
    distances = []
    for row in raw:
        if str(row['section_id']).strip() != sid:
            continue
        ch = row['channel']
        best[ch] = min(best.get(ch, row['document_rank']), row['document_rank'])
        if ch == 'dense':
            distances.append(float(row['dense_distance']))
    terms = sorted((1 / (60 + rank) for rank in best.values()), reverse=True)
    rrf = sum(t * w for t, w in zip(terms, (1., .5, .25, .125)))
    distance = min(distances) if distances else None
    bonus = 0. if distance is None else weight * max(0., 1. - distance / 2.)
    return distance, rrf, bonus, round(rrf + bonus, 6)


def kendall_common(left, right):
    """Kendall tau on shared section IDs, using unique ordinal ranks."""
    a = {r['section_id']: i for i, r in enumerate(left)}
    b = {r['section_id']: i for i, r in enumerate(right)}
    common = sorted(a.keys() & b.keys())
    pairs = list(itertools.combinations(common, 2))
    if not pairs:
        return len(common), None
    concordant = sum((a[x] - a[y]) * (b[x] - b[y]) > 0 for x, y in pairs)
    return len(common), (2 * concordant - len(pairs)) / len(pairs)


def plot_svg(path, aggregate):
    width, height = 760, 440
    x0, y0, w, h = 70, 45, 620, 310
    colors = {5: '#2563eb', 10: '#059669', 20: '#dc2626'}
    x = lambda v: x0 + w * v / max(WEIGHTS)
    y = lambda v: y0 + h * (1 - v)
    lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="white"/>',
             '<g font-family="Arial,sans-serif" font-size="13" fill="#1f2937">',
             '<text x="70" y="24" font-size="18">Similarity bonus sensitivity</text>']
    for v in (0, .25, .5, .75, 1):
        lines += [f'<line x1="{x0}" y1="{y(v)}" x2="{x0+w}" y2="{y(v)}" stroke="#ddd"/>',
                  f'<text x="58" y="{y(v)+4}" text-anchor="end">{v:.2f}</text>']
    for v in WEIGHTS:
        lines.append(f'<text x="{x(v)}" y="375" text-anchor="middle">{v:.3f}</text>')
    for k, color in colors.items():
        pts = ' '.join(f"{x(r['weight']):.2f},{y(r[f'mean_jaccard_{k}']):.2f}" for r in aggregate)
        lines.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.5"/>')
        for r in aggregate:
            lines.append(f'<circle cx="{x(r["weight"]):.2f}" cy="{y(r[f"mean_jaccard_{k}"]):.2f}" r="3" fill="{color}"/>')
    lines += ['<text x="380" y="405" text-anchor="middle">Dense similarity bonus weight</text>',
              '<text x="16" y="205" transform="rotate(-90 16 205)" text-anchor="middle">Mean Jaccard vs zero bonus</text>']
    for i, (k, color) in enumerate(colors.items()):
        lines.append(f'<text x="{210+i*125}" y="430" fill="{color}">Top {k}</text>')
    lines.append('</g></svg>')
    path.write_text('\n'.join(lines), encoding='utf-8')


def main():
    if sha(H / 'e4_manifest.json') != H_MANIFEST_SHA or sha(I / 'ablation_manifest.json') != I_MANIFEST_SHA:
        raise ValueError('Source manifest identity mismatch')
    hm = json.loads((H / 'e4_manifest.json').read_text(encoding='utf-8-sig'))
    im = json.loads((I / 'ablation_manifest.json').read_text(encoding='utf-8-sig'))
    input_hashes = {str(H / 'e4_manifest.json'): H_MANIFEST_SHA, str(I / 'ablation_manifest.json'): I_MANIFEST_SHA}
    for directory, manifest in ((H, hm), (I, im)):
        for name, digest in manifest['output_sha256'].items():
            if sha(directory / name) != digest:
                raise ValueError(f'Input checksum mismatch: {name}')
            input_hashes[str(directory / name)] = digest
    config = json.loads((H / 'e4_configuration.json').read_text(encoding='utf-8-sig'))
    if (config['rrf_k'], config['rank_origin'], config['depth_per_channel'], config['bonus_weight']) != (60, 1, 60, .1):
        raise ValueError('Unexpected source configuration')
    docs = jsonl(H / 'e4_document_candidate_rankings.jsonl')
    refs = {'zero': jsonl(I / 'rankings_C.jsonl'), 'point1': jsonl(I / 'rankings_D.jsonl'),
            '4h': jsonl(H / 'e4_corrected_section_rankings.jsonl')}
    if {r['case_id'] for r in docs} != set(CASES):
        raise ValueError('Unexpected case set')
    for rows in refs.values():
        if {r['case_id'] for r in rows} != set(CASES):
            raise ValueError('Unexpected reference case set')
    rankings, stability, movements, checks, parity = [], [], [], [], []
    for cid in CASES:
        raw = [r for r in docs if r['case_id'] == cid]
        sections = group_pool(raw)
        if any(sum(r['channel'] == ch for r in raw) != 60 for ch in ('dense', 'keyword')):
            raise ValueError(f'{cid}: incorrect candidate depth')
        fingerprint = pool_hash(raw)
        baseline = rank_weight(sections, 0.)
        if len(baseline) < 20:
            raise ValueError(f'{cid}: insufficient sections')
        for weight in WEIGHTS:
            if pool_hash(raw) != fingerprint:
                raise ValueError('Candidate pool changed')
            ranked = rank_weight(sections, weight)
            for row in ranked:
                d, rrf, bonus, final = independent_components(raw, row['section_id'], weight)
                valid = (row['dense_distance'] == d and abs(row['weighted_rrf'] - rrf) < 1e-12
                         and abs(row['similarity_bonus'] - bonus) < 1e-12 and row['final_score'] == final)
                if not valid:
                    raise ValueError(f"{cid}: score provenance failed for {row['section_id']}")
                checks.append({'case_id': cid, 'weight': weight, 'section_id': row['section_id'],
                    'dense_distance': d, 'weighted_rrf': rrf, 'bonus': bonus, 'final_score': final,
                    'keyword_only': d is None, 'valid': valid})
            top = ranked[:20]
            if weight in (0., .1):
                names = ('zero',) if weight == 0 else ('point1', '4h')
                for name in names:
                    reference = sorted((r for r in refs[name] if r['case_id'] == cid),
                                       key=lambda r: r.get('rank', r.get('final_rank', 0)))
                    if len(reference) != 20:
                        raise ValueError(f'{cid}: incomplete {name} reference')
                    for row, ref in zip(top, reference):
                        if row['section_id'] != ref['section_id'] or row['final_score'] != ref['final_score']:
                            raise ValueError(f'{cid}: weight {weight} differs from {name}')
            rankings.extend({'case_id': cid, **r} for r in top)
            record = {'case_id': cid, 'weight': weight}
            for k in (5, 10, 20):
                ov = overlap(baseline, ranked, k)
                record.update({f'shared_{k}': ov['shared'], f'jaccard_{k}': ov['jaccard']})
            common, tau = kendall_common(baseline[:20], top)
            record.update({'kendall_shared_sections': common, 'kendall_tau_shared': tau,
                           'ordered_equal': [r['section_id'] for r in baseline[:20]] == [r['section_id'] for r in top]})
            ar = {r['section_id']: r['rank'] for r in baseline[:20]}
            br = {r['section_id']: r['rank'] for r in top}
            shifts = [abs(br[s] - ar[s]) for s in ar.keys() & br.keys()]
            record.update({'mean_abs_shift_shared': statistics.mean(shifts) if shifts else None,
                           'added': len(br.keys() - ar.keys()), 'removed': len(ar.keys() - br.keys())})
            stability.append(record)
            for sid in sorted(ar.keys() | br.keys()):
                movements.append({'case_id': cid, 'weight': weight, 'section_id': sid,
                    'baseline_rank': ar.get(sid), 'weight_rank': br.get(sid),
                    'rank_change': br[sid] - ar[sid] if sid in ar and sid in br else None,
                    'status': 'shared' if sid in ar and sid in br else 'added' if sid in br else 'removed'})
            parity.append({'case_id': cid, 'weight': weight, 'candidate_sha256': fingerprint,
                           'union_sections': len(sections), 'parity': True})
    aggregate = []
    for weight in WEIGHTS:
        cases = [r for r in stability if r['weight'] == weight]
        item = {'weight': weight, 'cases': len(cases)}
        for k in (5, 10, 20):
            vals = [r[f'jaccard_{k}'] for r in cases]
            item[f'mean_jaccard_{k}'] = statistics.mean(vals)
            item[f'median_jaccard_{k}'] = statistics.median(vals)
        taus = [r['kendall_tau_shared'] for r in cases if r['kendall_tau_shared'] is not None]
        item['mean_kendall_tau_shared'] = statistics.mean(taus) if taus else None
        item['median_kendall_tau_shared'] = statistics.median(taus) if taus else None
        item['ordered_equal_cases'] = sum(r['ordered_equal'] for r in cases)
        aggregate.append(item)
    run_id = datetime.now(timezone.utc).strftime('step4j_bonus_sensitivity_%Y%m%dT%H%M%S%fZ')
    out = RESULTS / run_id
    out.mkdir(exist_ok=False)
    write_jsonl(out / 'rankings.jsonl', rankings)
    for name, rows in (('case_stability.csv', stability), ('rank_movements.csv', movements),
                       ('aggregate_stability.csv', aggregate), ('score_validation.csv', checks)):
        write_csv(out / name, rows)
    write_json(out / 'candidate_parity.json', parity)
    plot_svg(out / 'bonus_weight_vs_stability.svg', aggregate)
    table = '\n'.join(f"| {r['weight']:.3f} | {r['mean_jaccard_5']:.3f} | "
                      f"{r['mean_jaccard_10']:.3f} | {r['mean_jaccard_20']:.3f} | "
                      f"{r['median_jaccard_20']:.3f} |" for r in aggregate)
    (out / 'summary.md').write_text('# Step 4J exploratory sensitivity\n\n'
        'All comparisons use the zero-bonus baseline and the same saved candidates. '
        'Zero and 0.100 reproduce the specified references.\n\n'
        '| Weight | Mean J5 | Mean J10 | Mean J20 | Median J20 |\n|---:|---:|---:|---:|---:|\n'
        + table + '\n\nKendall tau is conditional on shared top-20 sections using ordinal ranks. '
        'Membership changes are reported separately. Stability measures ranking change, '
        'and cannot establish relevance or an optimal weight. Official benchmark BLOCKED.\n', encoding='utf-8')
    write_json(out / 'sensitivity_manifest.json', {'run_id': run_id, 'status': 'EXPLORATORY_REPLAY',
        'weights': list(WEIGHTS), 'cases': list(CASES), 'rrf_k': 60, 'rank_origin': 1,
        'rank_ordered_weights': [1., .5, .25, .125], 'distance': 'squared_l2; unit norms checked in Step 4H',
        'tie_break': 'six-decimal final score then original dense/keyword section insertion order',
        'kendall_scope': 'shared top-20 section IDs; ordinal ranks without ties',
        'input_sha256': input_hashes, 'output_sha256': {p.name: sha(p) for p in out.iterdir() if p.is_file()},
        'score_validations': len(checks), 'new_retrieval_calls': 0, 'official_benchmark_status': 'BLOCKED',
        'relevance_metrics': 'N/A_NO_ADJUDICATED_GOLD'})
    print(out)


if __name__ == '__main__':
    main()
