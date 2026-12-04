"""Fail-closed corpus locking and canonical, page-framed content hashes."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from .corpus import Page, encoded, valid_checkpoint
from .gallica import GallicaClient, GallicaError
from .indexing import INDEXING_VERSION, create_index_view, text_aggregate_sha256
from .pilot_validation import load_pilot
from .pilot_validation_v2 import POLICY_VERSION, deterministic_sample, evaluate_pilot_v2
from .storage import atomic_chunks, atomic_write
from .text_cleaning import CLEANING_VERSION, quality_flags


def archival_content(records: list[Page], annotations: dict[str, Any]) -> list[Page]:
    classes = {a["physical_page"]: a for a in annotations["pages"]}
    # Exclude observational timestamps and transport serialization hashes from the
    # content lock. Keep these in the rich original archival records and manifest receipts.
    fields = [
        "document_ark",
        "physical_page",
        "printed_page_label",
        "source_url",
        "title",
        "authors",
        "publication_year",
        "rights",
        "publishers",
        "institutions",
        "languages",
        "document_url",
        "raw_text",
        "cleaned_text",
        "cleaning_version",
    ]
    return [
        {
            **{k: p[k] for k in fields if k in p},
            "classification": classes[p["physical_page"]]["category"],
        }
        for p in sorted(records, key=lambda p: p["physical_page"])
    ]


def retrieval_content(records: list[Page]) -> list[Page]:
    return [{k: v for k, v in row.items() if k != "alto_sha256"} for row in records]


def jsonl_hash(rows: list[Page]) -> str:
    return hashlib.sha256(b"".join(encoded(p) + b"\n" for p in rows)).hexdigest()


def document_manifest(
    stable_id: str,
    records: list[Page],
    included: list[Page],
    excluded: list[Page],
    metadata: dict[str, Any],
    physical_pages: int,
    full_review: dict[str, Any],
) -> dict[str, Any]:
    if not records or {p["physical_page"] for p in records} != set(range(1, physical_pages + 1)):
        raise GallicaError("Cannot lock an incomplete physical document")
    if len(records) != physical_pages or len({p["document_ark"] for p in records}) != 1:
        raise GallicaError("Duplicate pages or mixed documents in archive")
    if (
        {p["physical_page"] for p in included} & {p["physical_page"] for p in excluded}
        or {p["physical_page"] for p in included + excluded} != set(range(1, physical_pages + 1))
        or len(included) + len(excluded) != physical_pages
    ):
        raise GallicaError("Every physical page must be included once or excluded with a reason")
    archive_hash = jsonl_hash(records)
    if (
        full_review.get("corpus_sha256") != archive_hash
        or full_review.get("systematic_unreadable_prose") is not False
        or full_review.get("reading_order_pass") is not True
        or full_review.get("hyphenation_pass") is not True
    ):
        raise GallicaError("Full corpus has unreviewed/systematically unreadable prose")
    wanted = deterministic_sample([p["physical_page"] for p in included])
    checks = {p["physical_page"]: p for p in full_review.get("prose_checks", [])}
    if len(wanted) < 10 or not all(
        checks.get(n, {}).get("readable") is True
        and checks.get(n, {}).get("reading_order_ok") is True
        for n in wanted
    ):
        raise GallicaError("Full-document deterministic prose review is incomplete")
    if any(p["cleaning_version"] != CLEANING_VERSION for p in records):
        raise GallicaError("Mixed or obsolete cleaning versions")
    times = [p["retrieved_at"] for p in records]
    flags = Counter(flag for p in records for flag in quality_flags(p["raw_text"]))
    ark = records[0]["document_ark"]
    return {
        "corpus_id": stable_id,
        "gallica_ark": ark,
        "catalogue_metadata": metadata,
        "source_url": records[0].get("document_url", records[0]["source_url"].split("/f")[0]),
        "source_api_urls": {
            "metadata": f"https://gallica.bnf.fr/services/OAIRecord?ark={ark}",
            "pagination": f"https://gallica.bnf.fr/services/Pagination?ark={ark}",
            "alto_template": f"https://gallica.bnf.fr/RequestDigitalElement?O={ark}&E=ALTO&Deb={{physical_page}}",
        },
        "rights_statements": records[0]["rights"],
        "reuse_caveat": (
            "Catalogue rights are not independent clearance; verify Gallica reuse terms."
        ),
        "total_physical_pages": physical_pages,
        "successfully_retrieved_pages": len(records),
        "failed_pages": [],
        "included_pages": [p["physical_page"] for p in included],
        "included_count": len(included),
        "excluded_pages": excluded,
        "excluded_count": len(excluded),
        "exclusions_by_category": dict(Counter(p["category"] for p in excluded)),
        "quality_flags": dict(flags),
        "blank_pages": [
            p["physical_page"] for p in records if "blank" in quality_flags(p["raw_text"])
        ],
        "short_pages": [
            p["physical_page"] for p in records if "very_short" in quality_flags(p["raw_text"])
        ],
        "table_like_pages": [
            p["physical_page"] for p in records if "table_like" in quality_flags(p["raw_text"])
        ],
        "fragmented_pages": [
            p["physical_page"]
            for p in records
            if "unusually_fragmented" in quality_flags(p["raw_text"])
        ],
        "cleaning_version": CLEANING_VERSION,
        "indexing_version": INDEXING_VERSION,
        "retrieval_timestamps": {"first": min(times), "last": max(times)},
        "page_provenance": [
            {
                "physical_page": p["physical_page"],
                "retrieved_at": p["retrieved_at"],
                "alto_sha256": p["alto_sha256"],
            }
            for p in records
        ],
        "raw_content_aggregate_sha256": text_aggregate_sha256(records, "raw_text"),
        "processed_content_aggregate_sha256": text_aggregate_sha256(records, "cleaned_text"),
        "index_text_aggregate_sha256": text_aggregate_sha256(included, "index_text"),
        "archival_instance_jsonl_sha256": archive_hash,
    }


def lock_corpus(
    plan_path: Path, manifest_path: Path, *, cache: Path = Path(".cache/gallica")
) -> dict[str, Any]:
    if manifest_path.exists():
        raise GallicaError(
            "A locked manifest already exists; verify it or choose a new output path"
        )
    plan = yaml.safe_load(plan_path.read_text())
    selected = {"bpt6k112791m", "bpt6k6209312q", "bpt6k4802281g"}
    if (
        len(plan["documents"]) != 3
        or {d["ark"] for d in plan["documents"]} != selected
        or len(plan["pilots"]) != 2
        or {p["ark"] for p in plan["pilots"]} != {"bpt6k6209312q", "bpt6k4802281g"}
    ):
        raise GallicaError("The selected lock must contain exactly three distinct documents")
    # Recompute both pilot gates; a stale serialized passed:true is not evidence.
    for pilot in plan["pilots"]:
        result = evaluate_pilot_v2(
            Path(pilot["corpus"]),
            pilot["ark"],
            json.loads(Path(pilot["annotations"]).read_text()),
            json.loads(Path(pilot["review"]).read_text()),
            failures=json.loads(Path(pilot["run"]).read_text())["failures"],
        )
        if not result["passed"]:
            raise GallicaError(f"Pilot does not pass v2: {pilot['ark']}")
    manifests = []
    combined_archive = []
    combined_index = []
    with GallicaClient(cache, offline=True) as client:
        for spec in plan["documents"]:
            folder = Path(spec["output"])
            rows = load_pilot(folder / "corpus.jsonl", spec["ark"])
            if not all(valid_checkpoint(client, p) for p in rows):
                raise GallicaError("Page provenance is invalid; refusing to lock")
            metadata = client.metadata(spec["ark"])
            total = len(client.pagination(spec["ark"]))
            annotations = json.loads(Path(spec["annotations"]).read_text())
            approvals = json.loads(Path(spec["approvals"]).read_text())
            full_review = json.loads(Path(spec["review"]).read_text())
            full_gate = evaluate_pilot_v2(
                folder / "corpus.jsonl", spec["ark"], annotations, full_review, expected_pages=total
            )
            if not full_gate["passed"]:
                raise GallicaError(f"Full scan/prose validation does not pass: {spec['ark']}")
            for annotation in annotations["pages"]:
                scan = annotation["scan"]
                path = scan["url"].removeprefix("https://gallica.bnf.fr")
                if client.provenance(path)["sha256"] != scan["sha256"]:
                    raise GallicaError("Reviewed full scan provenance changed")
            included, excluded, removals = create_index_view(rows, annotations, approvals)
            item = document_manifest(
                spec["corpus_id"], rows, included, excluded, vars(metadata), total, full_review
            )
            item["full_validation"] = full_gate
            receipt = json.loads((folder / "first_complete_run.json").read_text())
            item["ingestion_timestamp"] = receipt["finished_at"]
            item["perspective_source_type"] = spec["perspective_source_type"]
            item["limitations"] = spec["limitations"]
            item["header_footer_removal"] = removals
            content = archival_content(rows, annotations)
            index = retrieval_content(included)
            item["archival_content_sha256"] = jsonl_hash(content)
            item["retrieval_view_sha256"] = jsonl_hash(index)
            manifests.append(item)
            combined_archive.extend(content)
            combined_index.extend(index)
            atomic_chunks(folder / "retrieval.jsonl", (encoded(p) + b"\n" for p in included))
            atomic_chunks(folder / "exclusions.jsonl", (encoded(p) + b"\n" for p in excluded))
    combined_archive.sort(key=lambda p: (p["document_ark"], p["physical_page"]))
    combined_index.sort(key=lambda p: (p["document_ark"], p["physical_page"]))
    manifest = {
        "schema_version": 1,
        "status": "locked",
        "pilot_policy": POLICY_VERSION,
        "corpus_description": (
            "Bounded corpus of French published perspectives on Tunisia "
            "during the colonial period; not balanced historical coverage."
        ),
        "locked_at": datetime.now(UTC).isoformat(),
        "implementation_sha256": {
            name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
            for name in ["text_cleaning.py", "indexing.py", "pilot_validation_v2.py"]
        },
        "cleaning_version": CLEANING_VERSION,
        "indexing_version": INDEXING_VERSION,
        "documents": manifests,
        "total_physical_pages": len(combined_archive),
        "total_indexable_prose_pages": len(combined_index),
        "archival_corpus_sha256": jsonl_hash(combined_archive),
        "retrieval_view_sha256": jsonl_hash(combined_index),
        "hash_method": (
            "SHA-256 of UTF-8 canonical sorted-key compact JSON objects, one LF "
            "per page; page-framed text aggregates include ARK and physical page. "
            "Content locks exclude observational timestamps and transport hashes; "
            "original provenance is retained separately."
        ),
    }
    full = Path(plan["combined_output"])
    atomic_chunks(
        full / "archival_content_v2.jsonl", (encoded(p) + b"\n" for p in combined_archive)
    )
    atomic_chunks(full / "retrieval_content_v2.jsonl", (encoded(p) + b"\n" for p in combined_index))
    atomic_write(
        manifest_path, yaml.safe_dump(manifest, allow_unicode=True, sort_keys=False).encode()
    )
    return manifest


def verify_corpus(plan_path: Path, manifest_path: Path) -> dict[str, Any]:
    """Recompute content locks without rewriting the manifest or any page evidence."""
    plan = yaml.safe_load(plan_path.read_text())
    manifest = yaml.safe_load(manifest_path.read_text())
    if manifest.get("status") != "locked":
        raise GallicaError("Manifest is not locked")
    expected = {d["gallica_ark"]: d for d in manifest["documents"]}
    archival = []
    retrieval = []
    for spec in plan["documents"]:
        folder = Path(spec["output"])
        rows = load_pilot(folder / "corpus.jsonl", spec["ark"])
        annotations = json.loads(Path(spec["annotations"]).read_text())
        approvals = json.loads(Path(spec["approvals"]).read_text())
        included, _, _ = create_index_view(rows, annotations, approvals)
        content = archival_content(rows, annotations)
        index = retrieval_content(included)
        reference = expected[spec["ark"]]
        if (
            len(rows) != reference["total_physical_pages"]
            or text_aggregate_sha256(rows, "raw_text") != reference["raw_content_aggregate_sha256"]
            or text_aggregate_sha256(rows, "cleaned_text")
            != reference["processed_content_aggregate_sha256"]
            or jsonl_hash(content) != reference["archival_content_sha256"]
            or jsonl_hash(index) != reference["retrieval_view_sha256"]
        ):
            raise GallicaError(f"Content lock mismatch: {spec['ark']}")
        archival.extend(content)
        retrieval.extend(index)
    archival.sort(key=lambda p: (p["document_ark"], p["physical_page"]))
    retrieval.sort(key=lambda p: (p["document_ark"], p["physical_page"]))
    if (
        jsonl_hash(archival) != manifest["archival_corpus_sha256"]
        or jsonl_hash(retrieval) != manifest["retrieval_view_sha256"]
    ):
        raise GallicaError("Combined corpus content lock mismatch")
    return {
        "verified": True,
        "physical_pages": len(archival),
        "indexable_prose_pages": len(retrieval),
        "archival_corpus_sha256": manifest["archival_corpus_sha256"],
        "retrieval_view_sha256": manifest["retrieval_view_sha256"],
        "manifest_file_sha256": hashlib.sha256(manifest_path.read_bytes()).hexdigest(),
    }
