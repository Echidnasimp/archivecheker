"""Conservative, versioned transformations and review flags; never spelling correction."""

import re
import unicodedata
from collections import Counter
from collections.abc import Sequence

from .ocr_audit import indicators

CLEANING_VERSION = "1br.3"
WORD = re.compile(r"[^\W\d_]+(?:['’\-][^\W\d_]+)*", re.UNICODE)
# Lowercase alphabetic fragments only. Do not join numeric, capitalized, spaced,
# compound, apostrophe-bearing, or one-letter fragments. ALTO can duplicate the HYP.
HYPHEN = re.compile(r"(?P<left>[^\W\d_]{2,})-(?: -)?\r?\n(?P<right>[^\W\d_]{2,})(?![^\W\d_])")
# Preserve common lexical compound prefixes: their hyphen need not be a printer's break.
COMPOUND_PREFIXES = {
    "anti",
    "ex",
    "vice",
    "sous",
    "non",
    "demi",
    "mi",
    "quasi",
    "franco",
    "anglo",
    "porte",
    "peut",
    "bien",
    "mal",
    "sans",
    "avant",
    "après",
    "arrière",
    "outre",
    "nord",
    "sud",
    "est",
    "ouest",
    "cette",
    "notre",
    "votre",
    "leurs",
    "dans",
    "avec",
    "pour",
    "entre",
}


def clean_text(raw: str) -> tuple[str, list[str]]:
    operations: list[str] = []
    text = unicodedata.normalize("NFC", raw)
    if text != raw:
        operations.append("unicode_nfc")
    spaced = text.replace("\u00a0", " ").replace("\u202f", " ")
    if spaced != text:
        operations.append("normalize_nonbreaking_spaces")
    # Preserve the grammatical hyphen for clearly verbal French inversion.
    # Do not mistake lexical fragments such as avr-\nil or sole-\nil for inversion.
    inversions = 0
    inversion = re.compile(
        r"(?<![\w’'\-])(?P<verb>[^\W\d_]+)-(?: -)?\r?\n"
        r"(?P<subject>(?:t-)?(?:nous|vous|elles|elle|ils|il|on|je|tu))"
        r"(?![\w’'\-])"
    )
    common_verbs = {
        "a",
        "ai",
        "as",
        "ont",
        "est",
        "sont",
        "suis",
        "êtes",
        "sommes",
        "va",
        "vont",
        "dit",
        "fit",
        "fut",
        "voit",
        "doit",
        "peut",
        "veut",
        "sait",
        "fait",
        "prend",
        "rend",
        "vient",
        "tient",
        "dites",
        "faites",
    }

    def preserve_inversion(match: re.Match[str]) -> str:
        nonlocal inversions
        verb = match["verb"]
        if verb.casefold() not in common_verbs and not re.fullmatch(
            r".+(?:ons|ez|aient|ait|eront|erait|eraient|era|irent|it)", verb.casefold()
        ):
            return match[0]
        inversions += 1
        return verb + "-" + match["subject"]

    grammatical_compounds = 0
    compound = re.compile(
        r"(?<![\w’'\-])(?P<left>celui|celle|ceux|celles|moi|toi|lui|elle|elles|eux|nous|vous|soi|au|ci|là)"
        r"-(?: -)?\r?\n(?P<right>ci|là|mêmes|même|dessous|dessus|"
        r"delà|devant|dehors|dedans|bas|haut)"
        r"(?![\w’'\-])"
    )

    def preserve_compound(match: re.Match[str]) -> str:
        nonlocal grammatical_compounds
        left, right = match["left"], match["right"]
        if left in {"au", "ci"} and right not in {
            "dessus",
            "dessous",
            "delà",
            "devant",
            "dehors",
            "dedans",
        }:
            return match[0]
        if left == "là" and right not in {"bas", "haut", "dessus", "dessous"}:
            return match[0]
        if left not in {"au", "ci", "là"} and right not in {"ci", "là", "même", "mêmes"}:
            return match[0]
        grammatical_compounds += 1
        return left + "-" + right

    compounds = compound.sub(preserve_compound, spaced)
    if grammatical_compounds:
        operations.append(f"preserve_grammatical_compound:{grammatical_compounds}")
    working = inversion.sub(preserve_inversion, compounds)
    if inversions:
        operations.append(f"preserve_french_inversion:{inversions}")
    joins = 0

    def join(match: re.Match[str]) -> str:
        nonlocal joins
        left, right = match["left"], match["right"]
        before = working[match.start() - 1] if match.start() else ""
        after = working[match.end() : match.end() + 1]
        if (
            not left.islower()
            or not right.islower()
            or left in COMPOUND_PREFIXES
            or bool(before)
            and (before.isalnum() or before in "-'’")
            or bool(after)
            and (after.isalnum() or after in "-'’")
        ):
            return match[0]
        joins += 1
        return left + right

    cleaned = HYPHEN.sub(join, working)
    if joins:
        operations.append(f"join_clear_line_end_hyphenation:{joins}")
    return cleaned, operations


def quality_flags(raw: str) -> list[str]:
    flags = []
    tokens = WORD.findall(raw)
    if not raw.strip():
        flags.append("blank")
    elif len(raw.strip()) < 100 or len(tokens) < 20:
        flags.append("very_short")
    lines = [line for line in raw.splitlines() if line.strip()]
    nonspace = [c for c in raw if not c.isspace()]
    numeric_ratio = sum(c.isdigit() for c in nonspace) / len(nonspace) if nonspace else 0
    structured = sum(bool(re.search(r"\d.*\d", line)) for line in lines)
    if len(lines) >= 4 and (numeric_ratio >= 0.25 or structured / len(lines) >= 0.6):
        flags.append("table_like")
    if len(tokens) >= 20 and indicators([raw])["fragmented_word_ratio"] > 0.08:
        flags.append("unusually_fragmented")
    if "\ufffd" in raw:
        flags.append("replacement_character")
    return flags


def boundary_candidates(raw: str) -> tuple[list[str], list[str]]:
    lines = [re.sub(r"\s+", " ", line).strip() for line in raw.splitlines() if line.strip()]

    def eligible(values: list[str]) -> list[str]:
        return [v for v in values if 4 <= sum(c.isalpha() for c in v) and len(v) <= 100]

    return eligible(lines[:2]), eligible(lines[-2:])


def frequent_boundaries(pages: Sequence[list[str]]) -> Counter[str]:
    # Count distinct pages, never multiple occurrences on one page. No text is removed.
    return Counter(value for page in pages for value in {line.casefold() for line in page})
