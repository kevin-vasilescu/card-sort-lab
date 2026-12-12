"""Open-sort analysis orchestration."""

from dataclasses import dataclass

from card_sort_lab import cluster, naming, similarity
from card_sort_lab.loader import Study
from card_sort_lab.stats import wilson


@dataclass(frozen=True)
class Config:
    """Analysis options."""

    linkage: str = "average"
    cut: float | None = None
    clusters: int | None = None
    isolated_below: float = 0.5
    confidence: float = 0.95
    min_participants: int = 15


def analyze(study: Study, cfg: Config) -> dict[str, object]:
    """Run the open-sort analysis and return a plain, JSON-ready dictionary."""
    n_cards = len(study.cards)
    if cfg.clusters is not None and not 1 <= cfg.clusters <= n_cards:
        raise ValueError(f"clusters must be between 1 and {n_cards}")
    cut = cfg.cut if cfg.cut is not None else (0.5 if cfg.clusters is None else None)
    sim = similarity.compute(study)
    merges = cluster.agglomerate(sim, cfg.linkage)
    order = cluster.leaf_order(merges, n_cards)
    groups = cluster.cut(merges, n_cards, height=cut, k=cfg.clusters)
    cards = similarity.card_summary(sim, cfg.isolated_below)
    warnings = list(study.warnings)
    if len(study.participants) < cfg.min_participants:
        warnings.append(
            f"fewer than {cfg.min_participants} participants "
            f"({len(study.participants)}); structure may be unstable"
        )
    clusters_out = []
    for g in groups:
        name, alts = naming.name_cluster(study, g)
        clusters_out.append({
            "name": name, "cards": [study.cards[i] for i in g],
            "alternatives": [{"label": a, "participants": c} for a, c in alts],
        })
    matrix = [[sim.sim(i, j) for j in order] for i in order]
    intervals = [[None if i == j else _ci(sim, i, j, cfg.confidence) for j in order] for i in order]
    parts = similarity.participant_summary(study, sim)
    agreements = [float(p["agreement"]) for p in parts if p["agreement"] is not None]  # type: ignore[arg-type]
    return {
        "participants": len(study.participants), "n_cards": n_cards,
        "config": {"linkage": cfg.linkage, "cut": cut, "clusters": cfg.clusters,
                   "isolated_below": cfg.isolated_below, "confidence": cfg.confidence,
                   "min_participants": cfg.min_participants},
        "mean_similarity": similarity.overall_mean(sim),
        "mean_agreement": sum(agreements) / len(agreements) if agreements else None,
        "cophenetic_correlation": cluster.cophenetic_correlation(sim, merges),
        "clusters": clusters_out,
        "isolated": [c["card"] for c in cards if c["isolated"]],
        "cards": cards, "participant_table": parts,
        "order": [study.cards[i] for i in order],
        "matrix": matrix, "intervals": intervals,
        "merges": [{"height": m.height, "left": [study.cards[i] for i in m.left],
                    "right": [study.cards[i] for i in m.right], "size": m.size}
                   for m in merges],
        "warnings": warnings,
    }


def _ci(sim: similarity.Similarity, i: int, j: int, conf: float) -> list[float] | None:
    ci = wilson(sim.counts[(min(i, j), max(i, j))], sim.n, conf)
    return list(ci) if ci else None
