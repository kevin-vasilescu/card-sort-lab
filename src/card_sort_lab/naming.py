"""Participant-derived cluster names."""

from card_sort_lab.loader import Study

NO_LABEL = "(no consistent label)"


def name_cluster(study: Study, cluster: tuple[int, ...]) -> tuple[str, list[tuple[str, int]]]:
    """Name a cluster by the label most participants used for a matching category.

    A participant category matches when its Jaccard index with the cluster is at
    least 0.5. Returns the name and up to 5 alternatives with participant counts.
    """
    members = {study.cards[i] for i in cluster}
    voters: dict[str, set[str]] = {}
    for p in study.participants:
        groups: dict[str, set[str]] = {}
        for card, cat in study.placements[p].items():
            groups.setdefault(cat, set()).add(card)
        for cat, cs in groups.items():
            jac = len(members & cs) / len(members | cs)
            if jac >= 0.5 - 1e-9:
                voters.setdefault(cat, set()).add(p)
    ranked = sorted(((lab, len(ps)) for lab, ps in voters.items()), key=lambda t: (-t[1], t[0]))
    if not ranked:
        return NO_LABEL, []
    return ranked[0][0], ranked[1:6]
