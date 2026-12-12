"""Co-occurrence similarity and per-card and per-participant summaries."""

from dataclasses import dataclass
from itertools import combinations

from card_sort_lab.loader import Study

TOL = 1e-9


@dataclass(frozen=True)
class Similarity:
    """Similarity results.

    Attributes:
        cards: Card order.
        counts: Pair counts keyed by (i, j) with i < j.
        n: Number of participants.
    """

    cards: tuple[str, ...]
    counts: dict[tuple[int, int], int]
    n: int

    def sim(self, i: int, j: int) -> float:
        """Similarity of cards i and j."""
        if i == j:
            return 1.0
        return self.counts[(min(i, j), max(i, j))] / self.n

    def dist(self, i: int, j: int) -> float:
        """Distance of cards i and j."""
        return 1.0 - self.sim(i, j)


def compute(study: Study) -> Similarity:
    """Count co-placements for every unordered card pair."""
    cards = study.cards
    counts = {}
    for i, j in combinations(range(len(cards)), 2):
        counts[(i, j)] = sum(
            1 for p in study.participants
            if study.placements[p][cards[i]] == study.placements[p][cards[j]]
        )
    return Similarity(cards, counts, len(study.participants))


def overall_mean(s: Similarity) -> float | None:
    """Mean similarity over all unordered pairs."""
    if not s.counts:
        return None
    return sum(s.counts.values()) / (len(s.counts) * s.n)


def card_summary(s: Similarity, isolated_below: float) -> list[dict[str, object]]:
    """Mean and max similarity per card and the isolation flag."""
    out: list[dict[str, object]] = []
    m = len(s.cards)
    for i, card in enumerate(s.cards):
        others = [j for j in range(m) if j != i]
        if not others:
            out.append({"card": card, "mean": None, "max": None, "with": None, "isolated": False})
            continue
        sims = [s.sim(i, j) for j in others]
        best = max(others, key=lambda j: (round(s.sim(i, j), 12), -j))
        mx = s.sim(i, best)
        out.append({
            "card": card, "mean": sum(sims) / len(sims), "max": mx,
            "with": s.cards[best], "isolated": mx < isolated_below - TOL,
        })
    return out


def participant_summary(study: Study, s: Similarity) -> list[dict[str, object]]:
    """Category counts, singletons and agreement with the consensus per participant."""
    out: list[dict[str, object]] = []
    pairs = list(s.counts)
    for p in study.participants:
        place = study.placements[p]
        sizes: dict[str, int] = {}
        for c in study.cards:
            sizes[place[c]] = sizes.get(place[c], 0) + 1
        agree = 0
        for i, j in pairs:
            together = place[study.cards[i]] == place[study.cards[j]]
            consensus = s.sim(i, j) >= 0.5 - TOL
            agree += together == consensus
        out.append({
            "participant": p,
            "categories": len(sizes),
            "singletons": sum(1 for v in sizes.values() if v == 1),
            "mean_category_size": len(study.cards) / len(sizes),
            "agreement": agree / len(pairs) if pairs else None,
        })
    return out
