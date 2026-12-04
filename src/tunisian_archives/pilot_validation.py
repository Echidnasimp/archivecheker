"""Fail-closed pilot gates; semantic judgments require a content-bound manual review."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

from .corpus import Page, seal
from .gallica import GallicaError
from .text_cleaning import quality_flags


def load_pilot(path: Path, ark: str) -> list[Page]:
    pages = []
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if not isinstance(record, dict) or record.get("document_ark") != ark:
                raise ValueError("wrong document or non-object record")
            if record.get("record_sha256") != seal(record)["record_sha256"]:
                raise ValueError("record checksum mismatch")
            pages.append(record)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise GallicaError(f"Cannot validate pilot {path}: {exc}") from exc
    return pages


def evaluate_pilot(
    corpus: Path,
    ark: str,
    manual: dict[str, Any],
    *,
    expected_pages: int = 60,
) -> dict[str, Any]:
    """Use all physical pages as denominator; covers/blanks are not silently excluded."""
    pages = load_pilot(corpus, ark)
    physical = [p["physical_page"] for p in pages]
    expected = set(range(1, expected_pages + 1))
    complete = (
        len(pages) == expected_pages
        and set(physical) == expected
        and len(set(physical)) == len(physical)
    )
    flags = Counter(flag for p in pages for flag in quality_flags(p["raw_text"]))
    eligible = sum(
        not {"blank", "very_short"}.intersection(quality_flags(p["raw_text"]))
        for p in pages
        if p["physical_page"] in expected
    )
    digest = hashlib.sha256(corpus.read_bytes()).hexdigest()
    review_bound = (
        manual.get("corpus_sha256") == digest
        and bool(manual.get("pages_reviewed"))
        and bool(manual.get("notes"))
    )
    missing = expected - set(physical)
    maximum_eligible = eligible + len(missing)
    irrecoverable_quota_failure = maximum_eligible * 10 < expected_pages * 9
    explicit_manual_failure = review_bound and any(
        manual.get(key) is False
        for key in ["reading_order_pass", "hyphenation_pass", "readability_pass"]
    )
    gates = {
        "complete_page_evidence": complete,
        "no_unrecovered_api_failures": complete
        or (review_bound and manual.get("recorded_api_failures") == 0),
        "at_least_90_percent_nonempty_nonshort": complete and eligible * 10 >= expected_pages * 9,
        "manual_review_matches_corpus": review_bound,
        "no_systematically_broken_reading_order": review_bound
        and manual.get("reading_order_pass") is True,
        "no_systematic_false_hyphen_joining": review_bound
        and manual.get("hyphenation_pass") is True,
        "readable_prose": review_bound and manual.get("readability_pass") is True,
    }
    return {
        "ark": ark,
        "corpus_sha256": digest,
        "expected_pages": expected_pages,
        "successful_pages": len(pages),
        "missing_pages": sorted(missing),
        "maximum_possible_nonempty_nonshort_pages": maximum_eligible,
        "maximum_possible_nonempty_nonshort_ratio": maximum_eligible / expected_pages,
        "quota_irrecoverably_failed": irrecoverable_quota_failure,
        "status": (
            "failed"
            if irrecoverable_quota_failure or explicit_manual_failure
            else "passed"
            if all(gates.values())
            else "incomplete"
        ),
        "blank_pages": flags["blank"],
        "short_pages": flags["very_short"],
        "table_like_pages": flags["table_like"],
        "fragmented_pages": flags["unusually_fragmented"],
        "nonempty_nonshort_pages": eligible,
        "nonempty_nonshort_ratio": eligible / expected_pages,
        "gates": gates,
        "passed": all(gates.values()),
        "manual_review": manual,
    }
