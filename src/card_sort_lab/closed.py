"""Closed-sort analysis."""

from card_sort_lab.loader import Study
from card_sort_lab.normalize import card_key
from card_sort_lab.stats import wilson


def _rate(k: int, n: int, conf: float) -> dict[str, object]:
    ci = wilson(k, n, conf)
    return {"correct": k, "n": n, "rate": k / n if n else None,
            "ci": list(ci) if ci else None}


def analyze_closed(study: Study, expected: dict[str, str], threshold: float = 0.75,
                   confidence: float = 0.95) -> dict[str, object]:
    """Compute per-card, per-category, overall rates and the confusion matrix."""
    cats = sorted(set(expected.values()))
    n = len(study.participants)
    cards = []
    cat_tot = {c: [0, 0] for c in cats}
    confusion = {r: {c: 0 for c in cats} for r in cats}
    for card in sorted(expected, key=card_key):
        counts: dict[str, int] = {}
        for p in study.participants:
            counts[study.placements[p][card]] = counts.get(study.placements[p][card], 0) + 1
        modal = sorted(counts.items(), key=lambda t: (-t[1], t[0]))[0]
        exp = expected[card]
        correct = counts.get(exp, 0)
        row = _rate(correct, n, confidence)
        rate = correct / n
        cards.append({"card": card, "expected": exp, "modal": modal[0],
                      "modal_share": modal[1] / n, **row,
                      "flagged": rate < threshold - 1e-9})
        cat_tot[exp][0] += correct
        cat_tot[exp][1] += n
        for placed, k in counts.items():
            confusion[exp][placed] += k
    total_ok = sum(v[0] for v in cat_tot.values())
    total = sum(v[1] for v in cat_tot.values())
    return {
        "participants": n, "threshold": threshold, "confidence": confidence,
        "cards": cards,
        "categories": [{"category": c, **_rate(*cat_tot[c], confidence)} for c in cats],
        "overall": _rate(total_ok, total, confidence),
        "confusion": confusion,
    }
