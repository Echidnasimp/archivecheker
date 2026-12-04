"""v2.1 quality checks for derived index text; historical v2 remains unchanged."""

from __future__ import annotations

import hashlib
from collections import Counter
from pathlib import Path
from typing import Any

from .corpus import Page, encoded
from .index_normalization import (
    BOUNDARY,
    INDEX_NORMALIZATION_VERSION,
    normalize_index,
    policy_metadata,
)
from .pilot_validation_v2 import deterministic_sample, evaluate_pilot_v2

INDEX_POLICY_VERSION = "index-v2.1"


def decisions_for_pages(rows: list[Page]) -> list[Page]:
    return [
        d
        for row in rows
        for d in normalize_index(
            row["raw_text"], ark=row["document_ark"], physical_page=row["physical_page"]
        )[1]
    ]


def decisions_hash(decisions: list[Page]) -> str:
    return hashlib.sha256(b"".join(encoded(d) + b"\n" for d in decisions)).hexdigest()


def required_review_ids(decisions: list[Page]) -> set[str]:
    sample = deterministic_sample(list(range(len(decisions))), count=20)
    return {decisions[i]["decision_id"] for i in sample} | {
        d["decision_id"] for d in decisions if d["category"] != "join"
    }


def evaluate_index_quality(
    corpus: Path,
    annotations: dict[str, Any],
    historical_review: dict[str, Any],
    review: dict[str, Any],
    *,
    failures: list[Page],
) -> dict[str, Any]:
    import json

    rows = [json.loads(line) for line in corpus.read_text().splitlines()]
    ark = rows[0]["document_ark"]
    legacy = evaluate_pilot_v2(
        corpus, ark, annotations, historical_review, failures=failures, expected_pages=len(rows)
    )
    decisions = decisions_for_pages(rows)
    required = required_review_ids(decisions)
    checks = review.get("decision_checks", [])
    by_id = {c.get("decision_id"): c for c in checks}
    actual = {d["decision_id"]: d for d in decisions}
    valid = len(checks) == len(by_id) and set(by_id) <= set(actual)
    for key, check in by_id.items():
        decision = actual.get(key, {})
        valid = valid and all(
            check.get(field) == decision.get(field)
            for field in ["source_text", "result", "physical_page", "category"]
        )
        valid = valid and check.get("reviewed") is True and bool(check.get("notes"))
        valid = valid and check.get("verdict") in {
            "correct_join",
            "retain_flagged",
            "correct_compound",
        }
        if decision.get("category") == "join":
            valid = valid and check.get("verdict") == "correct_join"
        else:
            valid = valid and check.get("verdict") != "correct_join"
    corrections = []
    for example in historical_review["hyphenation"]["examples"]:
        if example["classification"] != "apparently_incorrect":
            continue
        matches = [
            d
            for d in decisions
            if d["physical_page"] == example["physical_page"] and d["source_text"] == example["raw"]
        ]
        corrections.append(
            {
                "physical_page": example["physical_page"],
                "raw": example["raw"],
                "historical_result": example["cleaned"],
                "expected_result": BOUNDARY.sub("-", example["raw"]),
                "results": [d["result"] for d in matches],
                "corrected": bool(matches)
                and all(
                    d["category"] != "join" and d["result"] == BOUNDARY.sub("-", example["raw"])
                    for d in matches
                ),
            }
        )
    gates = {
        "historical_nonhyphen_gates_still_pass": all(
            value
            for key, value in legacy["gates"].items()
            if key != "no_systematic_false_hyphen_joining"
        ),
        "content_bound_index_review": (
            review.get("ark") == ark
            and review.get("corpus_sha256") == legacy["corpus_sha256"]
            and review.get("policy_version") == INDEX_POLICY_VERSION
            and review.get("index_normalization_version") == INDEX_NORMALIZATION_VERSION
            and review.get("normalization_policy") == policy_metadata()
            and review.get("decisions_sha256") == decisions_hash(decisions)
        ),
        "all_required_decisions_manually_reviewed": valid and required <= set(by_id),
        "no_observed_false_concatenation": valid
        and all(c.get("false_concatenation") is False for c in checks)
        and review.get("false_concatenation_observed") is False,
        "known_historical_errors_corrected": all(c["corrected"] for c in corrections),
    }
    unresolved = [d for d in decisions if d["unresolved"]]
    return {
        "policy_version": INDEX_POLICY_VERSION,
        "ark": ark,
        "corpus_sha256": legacy["corpus_sha256"],
        "decisions_sha256": decisions_hash(decisions),
        "normalization_policy": policy_metadata(),
        "decision_counts": dict(Counter(d["category"] for d in decisions)),
        "total_decisions": len(decisions),
        "boundary_count": sum(d["boundary_count"] for d in decisions),
        "reviewed_decisions": len(checks),
        "deterministic_sample_ids": [
            decisions[i]["decision_id"]
            for i in deterministic_sample(list(range(len(decisions))), 20)
        ],
        "unresolved_decisions": len(unresolved),
        "unreviewed_unresolved": [
            d["decision_id"] for d in unresolved if d["decision_id"] not in by_id
        ],
        "known_error_corrections": corrections,
        "historical_v2_gate_passed": legacy["passed"],
        "gates": gates,
        "passed": all(gates.values()),
        "limitations": "Sampled joins, exhaustive retained/unresolved review; not zero-error OCR.",
    }
