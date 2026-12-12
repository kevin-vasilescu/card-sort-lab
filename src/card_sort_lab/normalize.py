"""Label and card normalization."""

import unicodedata


def norm_label(text: str) -> str:
    """Normalize a category label: NFKC, casefold, strip, collapse whitespace.

    Args:
        text: Raw label.

    Returns:
        The normalized label.
    """
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())


def card_key(card: str) -> tuple[str, str]:
    """Sort key ordering cards by (casefold, raw)."""
    return (card.casefold(), card)
