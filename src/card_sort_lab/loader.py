"""CSV loading and validation."""

import csv
from dataclasses import dataclass, field
from pathlib import Path

from card_sort_lab.normalize import card_key, norm_label


class DataError(Exception):
    """Raised when input data is invalid; carries every problem found."""

    def __init__(self, problems: list[str]) -> None:
        super().__init__("; ".join(problems))
        self.problems = problems


@dataclass(frozen=True)
class Study:
    """A validated card sort.

    Attributes:
        participants: Participant codes, ascending.
        cards: Cards ordered by (casefold, raw).
        placements: participant -> card -> normalized category.
        warnings: Non-fatal notes.
    """

    participants: tuple[str, ...]
    cards: tuple[str, ...]
    placements: dict[str, dict[str, str]]
    warnings: tuple[str, ...] = field(default_factory=tuple)


def _read(path: Path, required: list[str]) -> list[tuple[int, dict[str, str]]]:
    try:
        with path.open(encoding="utf-8-sig", newline="") as fh:
            reader = csv.reader(fh)
            rows = [(reader.line_num, r) for r in reader if r]
    except OSError as exc:
        raise DataError([f"cannot read {path.name}: {exc.strerror}"]) from exc
    except UnicodeDecodeError as exc:
        raise DataError([f"{path.name} is not valid UTF-8"]) from exc
    if not rows:
        raise DataError([f"{path.name} is empty"])
    header = [h.strip() for h in rows[0][1]]
    if header != required:
        raise DataError(
            [f"line 1: header must be {','.join(required)} (found {','.join(header)})"]
        )
    out: list[tuple[int, dict[str, str]]] = []
    problems: list[str] = []
    for line, row in rows[1:]:
        if len(row) != len(required):
            problems.append(f"line {line}: expected {len(required)} columns, found {len(row)}")
            continue
        out.append((line, dict(zip(required, (c.strip() for c in row), strict=True))))
    if problems:
        raise DataError(problems)
    if not out:
        raise DataError([f"{path.name} has a header but no rows"])
    return out


def load_expected(path: Path) -> dict[str, str]:
    """Load expected.csv into card -> normalized category."""
    expected: dict[str, str] = {}
    problems: list[str] = []
    for line, row in _read(path, ["card", "category"]):
        if not row["card"]:
            problems.append(f"line {line}: empty card")
        elif not row["category"]:
            problems.append(f"line {line}: empty category")
        elif row["card"] in expected:
            problems.append(f"line {line}: card '{row['card']}' listed twice")
        else:
            expected[row["card"]] = norm_label(row["category"])
    if problems:
        raise DataError(problems)
    return expected


def load_sort(path: Path, expected: dict[str, str] | None = None) -> Study:
    """Load and validate a sort.csv.

    Args:
        path: CSV with columns participant,category,card.
        expected: Optional card -> category map for a closed sort.

    Returns:
        A validated Study.

    Raises:
        DataError: With row-numbered problems.
    """
    rows = _read(path, ["participant", "category", "card"])
    problems: list[str] = []
    raw: dict[str, dict[str, tuple[str, str]]] = {}
    seen_cards: set[str] = set()
    allowed = set(expected.values()) if expected else None
    for line, row in rows:
        p, cat, card = row["participant"], row["category"], row["card"]
        if not p:
            problems.append(f"line {line}: empty participant")
            continue
        if not card:
            problems.append(f"line {line}: empty card")
            continue
        if not cat:
            problems.append(f"line {line}: empty category")
            continue
        seen_cards.add(card)
        if card in raw.setdefault(p, {}):
            problems.append(f"line {line}: participant {p} placed card '{card}' twice")
            continue
        raw[p][card] = (cat, norm_label(cat))
        if allowed is not None and norm_label(cat) not in allowed:
            problems.append(f"line {line}: category '{cat}' is not in the expected categories")
    cards = tuple(sorted(seen_cards, key=card_key))
    for p in sorted(raw):
        for c in cards:
            if c not in raw[p]:
                problems.append(f"participant {p} did not place card '{c}'")
    if expected is not None:
        if set(expected) != seen_cards:
            diff = sorted(set(expected) ^ seen_cards, key=card_key)
            problems.append("expected.csv cards differ from sort cards: " + ", ".join(diff))
    if problems:
        raise DataError(problems)
    warnings: list[str] = []
    merged = 0
    for p in raw:
        by_norm: dict[str, set[str]] = {}
        for rawcat, norm in raw[p].values():
            by_norm.setdefault(norm, set()).add(rawcat)
        merged += sum(len(v) - 1 for v in by_norm.values())
    if merged:
        warnings.append(f"{merged} category label(s) merged within a participant after normalization")
    lower: dict[str, set[str]] = {}
    for c in cards:
        lower.setdefault(c.casefold(), set()).add(c)
    for variants in lower.values():
        if len(variants) > 1:
            warnings.append("cards differ only by case: " + ", ".join(sorted(variants)))
    return Study(
        participants=tuple(sorted(raw)),
        cards=cards,
        placements={p: {c: v[1] for c, v in raw[p].items()} for p in raw},
        warnings=tuple(warnings),
    )
