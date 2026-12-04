"""Independent lexical normalization of raw OCR for the v2.1 index only."""

from __future__ import annotations

import hashlib
import re
import unicodedata
from functools import lru_cache
from importlib.metadata import version
from pathlib import Path
from typing import Any

import wordfreq
from wordfreq import zipf_frequency

from .corpus import encoded
from .text_cleaning import clean_text

INDEX_NORMALIZATION_VERSION = "1br.index4"
WORD_FREQ_VERSION = "3.1.1"
MINIMUM_ZIPF = 2.0
CONFIDENCE_MARGIN = 0.6
# Capture complete word/compound tokens, including inversion t-il and apostrophes.
TOKEN = r"['’]?[^\W\d_]+(?:[-'’][^\W\d_]+)*"
BREAK = r"-(?:[ \t]*-)?[ \t]*\r?\n[ \t]*"
CANDIDATE = re.compile(rf"(?<![\w'’\-])(?P<sequence>{TOKEN}(?:{BREAK}{TOKEN})+)(?![\w'’])")
BOUNDARY = re.compile(BREAK)
ALPHABETIC_BOUNDARY = re.compile(rf"(?<=[^\W\d_]){BREAK}(?=[^\W\d_])")


@lru_cache(maxsize=1)
def lexicon_hash() -> str:
    lexicon = Path(wordfreq.__file__).parent / "data" / "large_fr.msgpack.gz"
    return hashlib.sha256(lexicon.read_bytes()).hexdigest()


def policy_metadata() -> dict[str, Any]:
    installed = version("wordfreq")
    if installed != WORD_FREQ_VERSION:
        raise ValueError(f"Expected wordfreq {WORD_FREQ_VERSION}, found {installed}")
    return {
        "index_normalization_version": INDEX_NORMALIZATION_VERSION,
        "dependency": "wordfreq",
        "dependency_version": installed,
        "language": "fr",
        "wordlist": "large",
        "lexicon_sha256": lexicon_hash(),
        "minimum_zipf": MINIMUM_ZIPF,
        "confidence_margin": CONFIDENCE_MARGIN,
        "scoring_policy": (
            "Compare wordfreq.zipf_frequency(joined, fr, wordlist=large) with the "
            "hyphenated form. wordfreq tokenizes compounds and estimates multi-token "
            "frequency; this is lexical plausibility, not a compound dictionary. "
            "A winner must score >= minimum_zipf and exceed the other by >= margin. "
            "Existing inversion/grammatical preservation takes precedence. "
            "Scores are casefolded; apostrophes/within-token hyphens are retained. "
            "Ties and weak evidence preserve one hyphen and are flagged unresolved."
        ),
        "candidate_scope": (
            "Alphabetic tokens, including apostrophes/internal hyphens; all alphabetic "
            "line-boundary breaks independently checked for coverage. Multi-break words "
            "are scored together. Nonalphabetic layout/digit breaks remain unchanged."
        ),
        "unicode_policy": "NFC; NBSP and narrow NBSP become ordinary spaces",
        "source_offsets": "Character offsets in NFC/space-normalized raw_text, never cleaned_text",
        "unknown_policy": "Preserve one hyphen; require manual review; no spelling correction",
    }


@lru_cache(maxsize=16384)
def lexical_score(text: str) -> float:
    return float(zipf_frequency(text.casefold(), "fr", wordlist="large"))


def normalize_index(
    raw_text: str, *, ark: str = "", physical_page: int = 0
) -> tuple[str, list[dict[str, Any]]]:
    policy_metadata()  # Refuse silent changes to the lexical dependency.
    working = unicodedata.normalize("NFC", raw_text).replace("\u00a0", " ").replace("\u202f", " ")
    decisions: list[dict[str, Any]] = []

    def transform(match: re.Match[str]) -> str:
        fragments = BOUNDARY.split(match[0])
        joined, hyphenated = "".join(fragments), "-".join(fragments)
        joined_score, hyphenated_score = lexical_score(joined), lexical_score(hyphenated)
        structural, operations = clean_text(match[0])
        if structural == hyphenated and any(op.startswith("preserve_") for op in operations):
            category, result = "preserve_grammar", hyphenated
        elif joined_score >= MINIMUM_ZIPF and joined_score - hyphenated_score >= CONFIDENCE_MARGIN:
            category, result = "join", joined
        elif (
            hyphenated_score >= MINIMUM_ZIPF
            and hyphenated_score - joined_score >= CONFIDENCE_MARGIN
        ):
            category, result = "preserve_lexical", hyphenated
        else:
            category, result = "unresolved", hyphenated
        decision = {
            "document_ark": ark,
            "physical_page": physical_page,
            "source_text": match[0],
            "boundary_count": len(fragments) - 1,
            "fragments": fragments,
            "source_start": match.start(),
            "source_end": match.end(),
            "context": working[max(0, match.start() - 70) : match.end() + 70],
            "result": result,
            "category": category,
            "scores": {"joined_zipf": joined_score, "hyphenated_zipf": hyphenated_score},
            "minimum_zipf": MINIMUM_ZIPF,
            "confidence_margin": CONFIDENCE_MARGIN,
            "index_normalization_version": INDEX_NORMALIZATION_VERSION,
            "unresolved": category == "unresolved",
        }
        decision["decision_id"] = hashlib.sha256(encoded(decision)).hexdigest()
        decisions.append(decision)
        return result

    result = CANDIDATE.sub(transform, working)
    observed = list(ALPHABETIC_BOUNDARY.finditer(working))
    if any(
        not any(d["source_start"] <= b.start() and d["source_end"] >= b.end() for d in decisions)
        for b in observed
    ):
        raise ValueError("Uncovered alphabetic line-boundary hyphen; refusing silent processing")
    return result, decisions
