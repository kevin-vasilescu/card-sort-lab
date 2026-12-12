"""Fictional, synthetic sample studies, generated with a seeded RNG."""

import random
from pathlib import Path

CARDS_BOOK = {
    "fiction": ["Mystery novel", "Fantasy saga", "Romance", "Short stories"],
    "kids": ["Picture book", "Coloring set", "Early reader", "Puppet toy"],
    "reference": ["Atlas", "Dictionary", "Encyclopedia", "Thesaurus"],
    "stationery": ["Notebook", "Fountain pen", "Bookmark", "Desk lamp"],
}
LABELS_BOOK = {
    "fiction": ["Fiction", "Novels", "Stories"], "kids": ["Kids", "Children", "Young readers"],
    "reference": ["Reference", "Look-up", "Study aids"], "stationery": ["Stationery", "Gifts", "Accessories"],
}
CARDS_RECIPES = {
    "breakfast": ["Pancakes", "Omelette", "Porridge"],
    "soup": ["Tomato soup", "Lentil stew"],
    "salad": ["Greek salad", "Coleslaw"],
    "main": ["Roast chicken", "Beef chili", "Baked salmon"],
    "dessert": ["Apple pie", "Brownies", "Rice pudding"],
}


def _pick(rng: random.Random, items: list[str]) -> str:
    return items[min(int(rng.random() * len(items)), len(items) - 1)]


def open_study(groups: dict[str, list[str]], labels: dict[str, list[str]], n: int,
               seed: int, accuracy: float) -> str:
    """Generate an open-sort CSV text."""
    rng = random.Random(seed)
    names = list(groups)
    rows = ["participant,category,card"]
    for p in range(1, n + 1):
        label = {g: (_pick(rng, labels[g]) if rng.random() < 0.9 else "Misc") for g in names}
        for g in names:
            for card in groups[g]:
                dest = g if rng.random() < accuracy else _pick(rng, names)
                rows.append(f"P{p:02d},{label[dest] if dest in label else dest},{card}")
    return "\n".join(rows) + "\n"


def closed_study(n: int, seed: int, accuracy: float) -> tuple[str, str]:
    """Generate a closed-sort CSV and its expected.csv text."""
    rng = random.Random(seed)
    names = list(CARDS_RECIPES)
    rows = ["participant,category,card"]
    for p in range(1, n + 1):
        for g in names:
            for card in CARDS_RECIPES[g]:
                dest = g if rng.random() < accuracy else _pick(rng, names)
                rows.append(f"P{p:02d},{dest},{card}")
    exp = ["card,category"] + [f"{c},{g}" for g in names for c in CARDS_RECIPES[g]]
    return "\n".join(rows) + "\n", "\n".join(exp) + "\n"


def write_samples(out: Path) -> list[Path]:
    """Write the three sample studies to a directory."""
    out.mkdir(parents=True, exist_ok=True)
    closed, expected = closed_study(20, 303, 0.84)
    files = {
        "bookstore.sort.csv": open_study(CARDS_BOOK, LABELS_BOOK, 24, 101, 0.93),
        "recipes.sort.csv": closed,
        "recipes.expected.csv": expected,
    }
    paths = []
    for name, text in files.items():
        path = out / name
        path.write_text(text, encoding="utf-8", newline="\n")
        paths.append(path)
    return paths
