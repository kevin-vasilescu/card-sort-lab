"""Agglomerative clustering with deterministic tie-breaking."""

from dataclasses import dataclass

from card_sort_lab.similarity import Similarity
from card_sort_lab.stats import pearson

LINKAGES = ("average", "complete", "single")


@dataclass(frozen=True)
class Merge:
    """One merge step: height, child leaf orders (smaller min-card first)."""

    height: float
    left: tuple[int, ...]
    right: tuple[int, ...]

    @property
    def size(self) -> int:
        """Number of cards in the merged cluster."""
        return len(self.left) + len(self.right)


def _link(sim: Similarity, a: tuple[int, ...], b: tuple[int, ...], how: str) -> float:
    ds = [sim.dist(i, j) for i in a for j in b]
    if how == "complete":
        return max(ds)
    if how == "single":
        return min(ds)
    return sum(ds) / len(ds)


def agglomerate(sim: Similarity, linkage: str = "average") -> list[Merge]:
    """Cluster cards; returns merges in order. Card indices follow card order."""
    clusters: list[tuple[int, ...]] = [(i,) for i in range(len(sim.cards))]
    merges: list[Merge] = []
    while len(clusters) > 1:
        cand = []
        for x in range(len(clusters)):
            for y in range(x + 1, len(clusters)):
                a, b = clusters[x], clusters[y]
                lo, hi = (a, b) if min(a) < min(b) else (b, a)
                cand.append((_link(sim, a, b, linkage), min(lo), min(hi), lo, hi))
        best = min(c[0] for c in cand)
        ties = [c for c in cand if c[0] <= best + 1e-12]
        h, _, _, lo, hi = min(ties, key=lambda c: (c[1], c[2]))
        merges.append(Merge(h, lo, hi))
        clusters = [c for c in clusters if c != lo and c != hi] + [lo + hi]
    return merges


def leaf_order(merges: list[Merge], n: int) -> list[int]:
    """Dendrogram leaf order, depth first with the smaller min-card child first."""
    return list(merges[-1].left + merges[-1].right) if merges else list(range(n))


def cut(merges: list[Merge], n: int, height: float | None = None,
        k: int | None = None) -> list[tuple[int, ...]]:
    """Cut the tree by height or into exactly k clusters; ordered by min card."""
    clusters: list[tuple[int, ...]] = [(i,) for i in range(n)]
    for idx, m in enumerate(merges):
        if k is not None:
            if idx >= n - k:
                break
        elif height is None or m.height > height + 1e-9:
            break
        clusters = [c for c in clusters if c != tuple(sorted(m.left)) and c != tuple(sorted(m.right))]
        clusters.append(tuple(sorted(m.left + m.right)))
        clusters = [tuple(sorted(c)) for c in clusters]
    return sorted((tuple(sorted(c)) for c in clusters), key=min)


def cophenetic(merges: list[Merge], n: int) -> dict[tuple[int, int], float]:
    """Height of the merge that first joins each pair of cards."""
    out: dict[tuple[int, int], float] = {}
    for m in merges:
        for i in m.left:
            for j in m.right:
                out[(min(i, j), max(i, j))] = m.height
    return out


def cophenetic_correlation(sim: Similarity, merges: list[Merge]) -> float | None:
    """Pearson r between original and cophenetic distances."""
    coph = cophenetic(merges, len(sim.cards))
    keys = sorted(coph)
    return pearson([sim.dist(i, j) for i, j in keys], [coph[k] for k in keys])
