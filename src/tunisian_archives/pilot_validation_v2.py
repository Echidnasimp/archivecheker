"""Policy v2: physical completeness and scan-confirmed prose quality are independent."""

from __future__ import annotations

import hashlib
import re
from collections import Counter
from pathlib import Path
from typing import Any

from .pilot_validation import load_pilot
from .text_cleaning import CLEANING_VERSION, clean_text, quality_flags

POLICY_VERSION = "pilot-v2.0"
CATEGORIES = {"body_prose", "front_matter", "illustration_or_caption", "empty_or_unreadable_body"}


def deterministic_sample(numbers: list[int], count: int = 10) -> list[int]:
    ordered = sorted(set(numbers))
    if len(ordered) <= count:
        return ordered
    return [ordered[round(i * (len(ordered) - 1) / (count - 1))] for i in range(count)]


def evaluate_pilot_v2(
    corpus: Path,
    ark: str,
    annotations: dict[str, Any],
    review: dict[str, Any],
    *,
    failures: list[dict[str, Any]] | None = None,
    expected_pages: int = 60,
) -> dict[str, Any]:
    if expected_pages < 1:
        raise ValueError("Expected physical pages must be positive")
    records = load_pilot(corpus, ark)
    digest = hashlib.sha256(corpus.read_bytes()).hexdigest()
    rows = {r["physical_page"]: r for r in records}
    requested = set(range(1, expected_pages + 1))
    failure_pages = {f.get("physical_page") for f in (failures or [])}
    missing = requested - set(rows)
    unrecovered = sorted(p for p in missing if p in failure_pages)
    accounted = not (missing - failure_pages) and set(rows).issubset(requested)
    unique = len(rows) == len(records)
    bound = all(
        evidence.get("corpus_sha256") == digest
        and evidence.get("ark") == ark
        and evidence.get("policy_version") == POLICY_VERSION
        for evidence in [annotations, review]
    )
    evidence = annotations.get("pages", [])
    classified = {a.get("physical_page"): a for a in evidence}
    issues = []
    confirmed_body = []
    usable = []
    for number, row in sorted(rows.items()):
        a = classified.get(number, {})
        category = a.get("category")
        scan = a.get("scan", {})
        if category not in CATEGORIES or not a.get("justification"):
            issues.append(f"f{number}: missing classification/justification")
            continue
        if (
            scan.get("reviewed") is not True
            or not re.fullmatch(r"[0-9a-f]{64}", scan.get("sha256", ""))
            or scan.get("url")
            not in {
                f"https://gallica.bnf.fr/ark:/12148/{ark}/f{number}.thumbnail",
                f"https://gallica.bnf.fr/iiif/ark:/12148/{ark}/f{number}/full/256,/0/native.jpg",
            }
            or a.get("source_url") != row["source_url"]
        ):
            issues.append(f"f{number}: missing or mismatched reviewed scan provenance")
        body = a.get("contains_body_prose")
        if body is True:
            confirmed_body.append(number)
        elif body is not False:
            issues.append(f"f{number}: unassessed scan prose status")
        if (category in {"body_prose", "empty_or_unreadable_body"}) != (body is True):
            issues.append(f"f{number}: category contradicts scan prose evidence")
        if category == "body_prose":
            if {"blank", "very_short"}.intersection(quality_flags(row["raw_text"])):
                issues.append(f"f{number}: blank/short prose cannot count as usable")
            elif a.get("ocr_usable") is True:
                usable.append(number)
            else:
                issues.append(f"f{number}: prose usability unassessed")
        elif a.get("ocr_usable") is not False:
            issues.append(f"f{number}: nonusable category has inconsistent OCR usability")
    annotations_complete = (
        bound and len(classified) == len(evidence) and set(classified) == set(rows) and not issues
    )
    selected = deterministic_sample(usable)
    checks = {r.get("physical_page"): r for r in review.get("prose_checks", [])}
    prose_reviewed = len(selected) >= 10 and all(
        checks.get(n, {}).get("readable") is True
        and checks.get(n, {}).get("reading_order_ok") is True
        and bool(checks.get(n, {}).get("notes"))
        for n in selected
    )
    hyphens = review.get("hyphenation", {})
    examples = hyphens.get("examples", [])
    patterns = Counter(
        e.get("error_pattern")
        for e in examples
        if e.get("classification") == "apparently_incorrect" and e.get("error_pattern")
    )
    valid_examples = bool(examples) and all(
        e.get("physical_page") in rows
        and e.get("raw") in rows[e["physical_page"]]["raw_text"]
        and isinstance(e.get("cleaned"), str)
        and e["cleaned"] == clean_text(e["raw"])[0]
        and e["cleaned"] != e["raw"]
        and e["cleaned"] in rows[e["physical_page"]]["cleaned_text"]
        and e.get("classification") in {"clearly_correct", "uncertain", "apparently_incorrect"}
        and bool(e.get("reason"))
        for e in examples
    )
    hyphen_reviewed = (
        valid_examples
        and hyphens.get("cleaning_version") == CLEANING_VERSION
        and hyphens.get("systematic_false_joining") is False
        and bool(hyphens.get("notes"))
        and not any(n >= 2 for n in patterns.values())
    )
    denominator = len(confirmed_body)
    ratio = len(usable) / denominator if denominator else None
    gates = {
        "physical_pages_accounted": accounted and unique,
        "zero_unrecovered_api_failures": accounted
        and not missing
        and not unrecovered
        and not any(f.get("physical_page") is None for f in (failures or [])),
        "content_bound_review": bound,
        "corrected_cleaning_version": all(
            p.get("cleaning_version") == CLEANING_VERSION for p in records
        ),
        "all_successful_pages_classified_from_scans": annotations_complete,
        "at_least_30_usable_body_pages": len(usable) >= 30,
        "at_least_90_percent_confirmed_prose_usable": bool(
            denominator and len(usable) * 10 >= denominator * 9
        ),
        "ten_deterministic_prose_pages_readable_in_order": bound and prose_reviewed,
        "no_systematic_false_hyphen_joining": bound and hyphen_reviewed,
    }
    return {
        "policy_version": POLICY_VERSION,
        "ark": ark,
        "corpus_sha256": digest,
        "requested_physical_pages": expected_pages,
        "successfully_retrieved_pages": len(rows),
        "unaccounted_pages": sorted(missing - failure_pages),
        "unrecovered_api_failures": unrecovered,
        "classification_counts": dict(Counter(a.get("category") for a in evidence)),
        "confirmed_body_prose_pages": denominator,
        "usable_body_prose_pages": len(usable),
        "prose_ocr_ratio": ratio,
        "deterministic_prose_sample": selected,
        "annotation_issues": issues,
        "gates": gates,
        "passed": all(gates.values()),
        "status": "passed" if all(gates.values()) else "not_passed",
    }
