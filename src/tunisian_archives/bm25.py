"A deterministic French lexical BM25 baseline; no translation or generated answers."

from __future__ import annotations

import math
import re
import unicodedata
from collections import Counter, defaultdict
from typing import Any

from .corpus import Page

TOKENIZATION_VERSION = "2a.frlex1"
STOP = set(
    (
        "le la les un une des de du au aux et ou en dans sur pour par avec"
        " sans ce ces cet cette est sont a à d l c j m n s t y il elle ils"
        " elles nous vous on que qui quoi dont se ne pas plus son sa ses l"
        "eur leurs"
    ).split()
)


def tokens(text: str) -> list[str]:
    normalized = unicodedata.normalize("NFKD", text.casefold().replace("œ", "oe"))
    normalized = "".join(c for c in normalized if not unicodedata.combining(c))
    words = re.findall(r"[^\W_]+", normalized, re.UNICODE)
    # Apostrophes/hyphens split into tokens; light French plural folding only.
    return [
        w[:-1] if len(w) > 4 and w.endswith(("s", "x")) and not w.endswith("ss") else w
        for w in words
        if w not in STOP and len(w) > 1
    ]


class BM25:
    def __init__(self, chunks: list[Page], metadata: dict[str, Any] | None = None) -> None:
        if not chunks or len({c["chunk_id"] for c in chunks}) != len(chunks):
            raise ValueError("Search requires a nonempty unique chunk export")
        self.chunks = sorted(chunks, key=lambda c: c["chunk_id"])
        self.metadata = metadata or {}
        self.k1, self.b = 1.5, 0.75
        self.postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
        self.lengths = []
        for number, chunk in enumerate(self.chunks):
            counts = Counter(tokens(chunk["text"]))
            self.lengths.append(sum(counts.values()))
            for token, count in counts.items():
                self.postings[token].append((number, count))
        self.average_length = sum(self.lengths) / len(self.chunks) or 1.0

    def search(self, query: str, limit: int = 5) -> list[Page]:
        if limit < 1:
            raise ValueError("Search limit must be positive")
        terms = sorted(set(tokens(query)))
        scores: dict[int, float] = defaultdict(float)
        n = len(self.chunks)
        for term in terms:
            posting = self.postings.get(term, [])
            idf = math.log1p((n - len(posting) + 0.5) / (len(posting) + 0.5))
            for i, tf in posting:
                denominator = tf + self.k1 * (
                    1 - self.b + self.b * self.lengths[i] / self.average_length
                )
                scores[i] += idf * tf * (self.k1 + 1) / denominator
        ranked = sorted(scores, key=lambda i: (-scores[i], self.chunks[i]["chunk_id"]))[:limit]
        results = []
        for rank, i in enumerate(ranked, 1):
            chunk = self.chunks[i]
            offset = 0
            for word in re.finditer(r"[^\W_]+", chunk["text"]):
                if set(tokens(word[0])) & set(terms):
                    offset = max(0, word.start() - 80)
                    break
            end = min(len(chunk["text"]), offset + 500)
            results.append(
                {
                    **chunk,
                    "rank": rank,
                    "score": scores[i],
                    "excerpt": ("…" if offset else "")
                    + chunk["text"][offset:end]
                    + ("…" if end < len(chunk["text"]) else ""),
                    "excerpt_char_start": offset,
                    "excerpt_char_end": end,
                }
            )
        return results
