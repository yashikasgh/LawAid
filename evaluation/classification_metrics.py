from __future__ import annotations

from typing import Iterable, Sequence


def multilabel_metrics(gold: Sequence[Iterable[str]], predicted: Sequence[Iterable[str]]) -> dict:
    if len(gold) != len(predicted):
        raise ValueError("gold and predicted must contain the same number of cases")
    tp = fp = fn = 0
    exact = 0
    labels = set()
    for truth, guess in zip(gold, predicted):
        t, p = set(truth), set(guess)
        labels.update(t | p)
        tp += len(t & p); fp += len(p - t); fn += len(t - p)
        exact += int(t == p)
    def prf(a: int, b: int, c: int) -> tuple[float, float, float]:
        precision = a / (a + b) if a + b else 0.0
        recall = a / (a + c) if a + c else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        return precision, recall, f1
    micro = prf(tp, fp, fn)
    per_label = []
    for label in sorted(labels):
        ltp = sum(label in set(t) and label in set(p) for t, p in zip(gold, predicted))
        lfp = sum(label not in set(t) and label in set(p) for t, p in zip(gold, predicted))
        lfn = sum(label in set(t) and label not in set(p) for t, p in zip(gold, predicted))
        per_label.append(prf(ltp, lfp, lfn))
    macro = tuple(sum(row[i] for row in per_label) / len(per_label) for i in range(3)) if per_label else (0.0, 0.0, 0.0)
    return {"micro_precision": micro[0], "micro_recall": micro[1], "micro_f1": micro[2], "macro_precision": macro[0], "macro_recall": macro[1], "macro_f1": macro[2], "exact_match_accuracy": exact / len(gold) if gold else None, "case_count": len(gold)}


def paired_bootstrap_ci(values_a: Sequence[float], values_b: Sequence[float], seed: int = 2026, replicates: int = 10000) -> dict:
    if len(values_a) != len(values_b):
        raise ValueError("paired samples must have equal length")
    if not values_a:
        return {"mean_difference": None, "ci_95": None, "n": 0}
    import random
    rng = random.Random(seed)
    diffs = [a - b for a, b in zip(values_a, values_b)]
    samples = []
    for _ in range(replicates):
        samples.append(sum(rng.choice(diffs) for _ in diffs) / len(diffs))
    samples.sort()
    return {"mean_difference": sum(diffs) / len(diffs), "ci_95": [samples[int(.025 * (replicates - 1))], samples[int(.975 * (replicates - 1))]], "n": len(diffs), "seed": seed, "replicates": replicates}
