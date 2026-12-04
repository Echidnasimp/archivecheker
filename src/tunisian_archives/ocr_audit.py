"""Descriptive signals, never a definitive OCR score or language model."""

import re
import unicodedata
from typing import TypedDict


class Indicators(TypedDict):
    total_characters: int
    total_words: int
    alphabetic_character_ratio: float
    invalid_character_ratio: float
    fragmented_word_ratio: float
    empty_page_ratio: float | None
    sampled_pages: int
    retrieved_pages: int


def sample_pages(orders: list[int]) -> list[int]:
    if not orders:
        return []
    # Interior pages reduce cover bias. Physical orders, not printed page numbers.
    return sorted({orders[round((len(orders) - 1) * fraction)] for fraction in (0.1, 0.5, 0.9)})


def indicators(pages: list[str], attempted: int | None = None) -> Indicators:
    text = "\n".join(pages)
    chars = sum(map(len, pages))  # Exclude artificial page separators.
    words = re.findall(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*", text, re.UNICODE)
    invalid = sum(
        c == "\ufffd" or unicodedata.category(c) in {"Cc", "Cs", "Co", "Cn"}
        for c in text
        if c not in "\n\r\t"
    )
    # Single letters except frequent French a/à/y, plus alphabetic runs split by line-end hyphens.
    fragments = sum(len(w) == 1 and w.lower() not in {"a", "à", "y"} for w in words)
    fragments += len(re.findall(r"[^\W\d_]-[ \t-]*(?:\r?\n)[^\W\d_]", text))
    return {
        "total_characters": chars,
        "total_words": len(words),
        "alphabetic_character_ratio": sum(c.isalpha() for c in text) / chars if chars else 0,
        "invalid_character_ratio": invalid / chars if chars else 0,
        "fragmented_word_ratio": min(fragments / len(words), 1) if words else 0,
        "empty_page_ratio": sum(not p.strip() for p in pages) / len(pages) if pages else None,
        "sampled_pages": attempted if attempted is not None else len(pages),
        "retrieved_pages": len(pages),
    }
