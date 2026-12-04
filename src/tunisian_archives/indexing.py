"""A separate, evidence-preserving text view; no search engine or retrieval algorithm."""

from __future__ import annotations

import hashlib
import math
import re
import unicodedata
from collections import Counter
from typing import Any

from .corpus import Page, encoded
from .gallica import GallicaError
from .index_normalization import INDEX_NORMALIZATION_VERSION, normalize_index, policy_metadata
from .text_cleaning import CLEANING_VERSION, clean_text, quality_flags

INDEXING_VERSION = "1br.index3"


def normalized_line(line: str) -> str:
    return " ".join(unicodedata.normalize("NFC", line).split()).casefold()


def boundary_positions(lines: list[str], width: int = 3) -> tuple[set[int], set[int]]:
    nonempty = [i for i, line in enumerate(lines) if line.strip()]
    return set(nonempty[:width]), set(nonempty[-width:])


def text_aggregate_sha256(records: list[Page], field: str) -> str:
    """Canonical JSONL frames retain document/page boundaries, even for empty pages."""
    digest = hashlib.sha256()
    for row in sorted(records, key=lambda p: (p["document_ark"], p["physical_page"])):
        digest.update(
            encoded(
                {
                    "document_ark": row["document_ark"],
                    "physical_page": row["physical_page"],
                    field: row[field],
                }
            )
            + b"\n"
        )
    return digest.hexdigest()


def create_index_view(
    records: list[Page],
    annotations: dict[str, Any],
    approvals: dict[str, Any],
    *,
    index_normalization_version: str | None = None,
) -> tuple[list[Page], list[Page], dict[str, Any]]:
    if not records:
        raise GallicaError("Cannot index an empty archive")
    ark = records[0]["document_ark"]
    if any(p["document_ark"] != ark for p in records):
        raise GallicaError("Header approval must be applied to exactly one document")
    archive_hash = hashlib.sha256(b"".join(encoded(p) + b"\n" for p in records)).hexdigest()
    if any(
        e.get("ark") != ark or e.get("corpus_sha256") != archive_hash
        for e in [annotations, approvals]
    ):
        raise GallicaError("Classification/header approval is not bound to this document content")
    classes = {a["physical_page"]: a for a in annotations.get("pages", [])}
    if set(classes) != {p["physical_page"] for p in records}:
        raise GallicaError("Every physical page needs an exclusion or body classification")
    if index_normalization_version not in {None, INDEX_NORMALIZATION_VERSION}:
        raise GallicaError("Unsupported index normalization version")
    transformed = (
        {
            p["physical_page"]: normalize_index(
                p["raw_text"], ark=ark, physical_page=p["physical_page"]
            )
            for p in records
        }
        if index_normalization_version
        else {}
    )
    body = [p for p in records if classes[p["physical_page"]]["category"] == "body_prose"]
    counts: dict[str, Counter[str]] = {"top": Counter(), "bottom": Counter()}
    folios: Counter[str] = Counter()
    for page in body:
        lines = (
            transformed[page["physical_page"]][0]
            if index_normalization_version
            else clean_text(page["raw_text"])[0]
        ).splitlines()
        for position, indices in zip(["top", "bottom"], boundary_positions(lines), strict=True):
            counts[position].update({normalized_line(lines[i]) for i in indices})
            if any(_printed_number(lines[i], page["printed_page_label"]) for i in indices):
                folios[position] += 1
    minimum = max(5, math.ceil(len(body) * 0.1))
    approved = []
    ignored = []
    for rule in approvals.get("rules", []):
        if (
            not rule.get("reason")
            or len(set(rule.get("reviewed_pages", []))) < 2
            or rule.get("position") not in counts
        ):
            raise GallicaError("Boundary removal requires manual document-specific evidence")
        if rule.get("approved") is not True:
            raise GallicaError("A boundary rule must be explicitly manually approved")
        if rule.get("kind") == "page_number":
            if folios[rule["position"]] >= minimum:
                approved.append(rule)
            else:
                ignored.append(rule.get("id", "unnamed"))
            continue
        text = normalized_line(rule.get("text", ""))
        # Ordinary sentences are not accepted as running-head rules. Exact boundary
        # matching and explicit approval are both necessary; frequency alone never removes.
        title_like = (
            bool(text)
            and len(text) <= 90
            and len(text.split()) <= 10
            and not re.search(r"[.!?;:]$", text)
        )
        if title_like and counts[rule["position"]][text] >= minimum:
            approved.append(rule)
        else:
            ignored.append(rule.get("id", "unnamed"))
    included = []
    excluded = []
    removed_counts: Counter[str] = Counter()
    for page in sorted(records, key=lambda p: p["physical_page"]):
        annotation = classes[page["physical_page"]]
        category = annotation["category"]
        base = {
            k: page[k]
            for k in [
                "document_ark",
                "physical_page",
                "printed_page_label",
                "title",
                "authors",
                "publication_year",
                "source_url",
                "alto_sha256",
            ]
        }
        if index_normalization_version:
            base.update(
                archival_cleaning_version=page["cleaning_version"],
                index_normalization_version=index_normalization_version,
            )
        if category != "body_prose" or {"blank", "very_short"}.intersection(
            quality_flags(page["raw_text"])
        ):
            excluded.append(
                {
                    **base,
                    "category": category,
                    "reason": annotation["justification"],
                    "subtype": annotation.get("subtype"),
                    "indexable": False,
                }
            )
            continue
        text, operations = (
            clean_text(page["raw_text"])
            if not index_normalization_version
            else (transformed[page["physical_page"]][0], [])
        )
        lines = text.splitlines()
        top, bottom = boundary_positions(lines)
        removed = []
        for i, line in enumerate(lines):
            for rule in approved:
                indices = top if rule["position"] == "top" else bottom
                if i not in indices:
                    continue
                if rule.get("kind") == "page_number":
                    label = str(page["printed_page_label"] or "").casefold()
                    match = re.fullmatch(r"[\s—–.\-]*([0-9]+|[ivxlcdm]+)[\s—–.\-]*", line, re.I)
                    matches = bool(label and match and match[1].casefold() == label)
                else:
                    matches = normalized_line(line) == normalized_line(rule["text"])
                if matches:
                    removed.append(
                        {
                            "cleaned_line_number": i + 1,
                            "text": line,
                            "boundary": rule["position"],
                            "approval_id": rule["id"],
                        }
                    )
                    removed_counts[rule["id"]] += 1
                    break
        removed_indices = {r["cleaned_line_number"] - 1 for r in removed}
        if index_normalization_version:
            for removal in removed:
                removal["index_normalized_line_number"] = removal.pop("cleaned_line_number")
        index_text = "\n".join(line for i, line in enumerate(lines) if i not in removed_indices)
        included.append(
            {
                **base,
                "indexable": True,
                "category": "body_prose",
                "index_text": index_text,
                "removed_lines": removed,
                "quality_flags": page["quality_flags"],
                "cleaning_operations": operations,
                "cleaning_version": CLEANING_VERSION,
                "indexing_version": index_normalization_version or INDEXING_VERSION,
                **(
                    {
                        "archival_cleaning_version": page["cleaning_version"],
                        "index_normalization_version": index_normalization_version,
                        "normalization_policy": policy_metadata(),
                        "normalization_decisions": transformed[page["physical_page"]][1],
                        "quality_flags": page["quality_flags"]
                        + (
                            ["retained_hyphenation"]
                            if any(
                                d["category"] != "join"
                                for d in transformed[page["physical_page"]][1]
                            )
                            else []
                        )
                        + (
                            ["unresolved_hyphenation"]
                            if any(d["unresolved"] for d in transformed[page["physical_page"]][1])
                            else []
                        ),
                    }
                    if index_normalization_version
                    else {}
                ),
            }
        )
    if index_normalization_version:
        for page in included:
            page.pop("cleaning_version")
            page.pop("cleaning_operations")
    return (
        included,
        excluded,
        {
            "minimum_boundary_pages": minimum,
            "removed_lines": dict(removed_counts),
            "ignored_approval_rules": ignored,
        },
    )


def _printed_number(line: str, label: str | None) -> bool:
    match = re.fullmatch(r"[\s—–.\-]*([0-9]+|[ivxlcdm]+)[\s—–.\-]*", line, re.I)
    return bool(label and match and match[1].casefold() == label.casefold())
