"""Offline v2.1 lock with a staged export directory and exclusive manifest commit point."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from .corpus import Page, encoded, valid_checkpoint
from .corpus_lock import archival_content, jsonl_hash
from .gallica import GallicaClient, GallicaError
from .index_normalization import INDEX_NORMALIZATION_VERSION, policy_metadata
from .index_quality import INDEX_POLICY_VERSION, decisions_for_pages, evaluate_index_quality
from .indexing import create_index_view, text_aggregate_sha256
from .storage import atomic_write
from .text_cleaning import CLEANING_VERSION, quality_flags

SELECTED = {"bpt6k112791m": 273, "bpt6k6209312q": 126, "bpt6k4802281g": 226}


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text())


def export_bytes(rows: list[Page]) -> bytes:
    return b"".join(encoded(row) + b"\n" for row in rows)


def prepare_lock(
    plan_path: Path, cache: Path = Path(".cache/gallica")
) -> tuple[dict[str, Any], dict[str, bytes]]:
    """All gates and provenance checks precede any official output writes."""
    plan = yaml.safe_load(plan_path.read_text())
    if (
        plan.get("policy_version") != INDEX_POLICY_VERSION
        or plan.get("normalization") != policy_metadata()
    ):
        raise GallicaError("Wrong v2.1 plan/lexical policy")
    if plan.get("dependency_lock_sha256") != file_hash(Path("uv.lock")):
        raise GallicaError("Dependency lock file changed")
    specs = plan["documents"]
    if len(specs) != 3 or {s["ark"] for s in specs} != set(SELECTED):
        raise GallicaError("Exactly the selected three documents are required")
    payloads: dict[str, bytes] = {}
    documents = []
    archives = []
    indexes = []
    with GallicaClient(cache, offline=True) as client:
        for spec in specs:
            # Hashes bind all reused reviews, decisions, classifications and approvals.
            for path, digest in spec["input_sha256"].items():
                if file_hash(Path(path)) != digest:
                    raise GallicaError(f"Reused evidence changed: {path}")
            required_paths = {
                spec[k]
                for k in [
                    "corpus",
                    "annotations",
                    "historical_review",
                    "approvals",
                    "scan_decisions",
                    "scan_provenance",
                    "historical_gate",
                    "run",
                    "index_review",
                ]
            }
            if not required_paths <= set(spec["input_sha256"]):
                raise GallicaError("Plan must pin every evidence input")
            rows = [json.loads(line) for line in Path(spec["corpus"]).read_text().splitlines()]
            total = SELECTED[spec["ark"]]
            if [r["physical_page"] for r in rows] != list(range(1, total + 1)):
                raise GallicaError("Incomplete/duplicate physical sequence")
            if any(
                r["document_ark"] != spec["ark"] or not valid_checkpoint(client, r) for r in rows
            ):
                raise GallicaError("Archival record/cache provenance mismatch")
            if any(r["cleaning_version"] != CLEANING_VERSION for r in rows):
                raise GallicaError("Archival cleaning version changed")
            run = read_json(spec["run"])
            if run["interrupted"] or run["failures"]:
                raise GallicaError("Unrecovered archival ingestion failure")
            annotations = read_json(spec["annotations"])
            old_review = read_json(spec["historical_review"])
            approvals = read_json(spec["approvals"])
            scan_decisions = read_json(spec["scan_decisions"])
            scans = read_json(spec["scan_provenance"])
            archive_hash = file_hash(Path(spec["corpus"]))
            if (
                scan_decisions["corpus_sha256"] != archive_hash
                or scan_decisions["ark"] != spec["ark"]
                or scan_decisions["scan_manifest_sha256"]
                != file_hash(Path(spec["scan_provenance"]))
                or scan_decisions["reviewed_physical_pages"] != list(range(1, total + 1))
                or scans["failures"]
                or set(scans["pages"]) != set(map(str, range(1, total + 1)))
            ):
                raise GallicaError("Reused scan decisions are not bound to this complete archive")
            for annotation in annotations["pages"]:
                scan = annotation["scan"]
                path = scan["url"].removeprefix("https://gallica.bnf.fr")
                recorded = scans["pages"][str(annotation["physical_page"])]
                if (
                    recorded["sha256"] != scan["sha256"]
                    or client.provenance(path)["sha256"] != scan["sha256"]
                    or file_hash(Path(recorded["cache_body"])) != scan["sha256"]
                ):
                    raise GallicaError("Cached scan evidence hash changed")
            metadata = client.metadata(spec["ark"])
            if len(client.pagination(spec["ark"])) != total:
                raise GallicaError("Authoritative physical pagination mismatch")
            review = read_json(spec["index_review"])
            # New review is additionally bound to exact reused file hashes.
            reuse_hashes = {
                p: h for p, h in spec["input_sha256"].items() if p != spec["index_review"]
            }
            if review.get("reused_input_sha256") != reuse_hashes:
                raise GallicaError("Index review was based on different historical evidence")
            gate = evaluate_index_quality(
                Path(spec["corpus"]), annotations, old_review, review, failures=run["failures"]
            )
            if not gate["passed"]:
                raise GallicaError(f"Index v2.1 quality gate failed: {spec['ark']}")
            included, excluded, removals = create_index_view(
                rows,
                annotations,
                approvals,
                index_normalization_version=INDEX_NORMALIZATION_VERSION,
            )
            if len(included) + len(excluded) != total:
                raise GallicaError("Invalid inclusion/exclusion partition")
            decisions = decisions_for_pages(rows)
            name = spec["name"]
            if name not in {"lanessan", "brieux", "viollis"}:
                raise GallicaError("Invalid document export name")
            payloads[f"{name}/retrieval.jsonl"] = export_bytes(included)
            payloads[f"{name}/exclusions.jsonl"] = export_bytes(excluded)
            payloads[f"{name}/normalization_decisions.jsonl"] = export_bytes(decisions)
            content = archival_content(rows, annotations)
            archives.extend(content)
            indexes.extend(included)
            documents.append(
                {
                    "corpus_id": spec["corpus_id"],
                    "gallica_ark": spec["ark"],
                    "catalogue_metadata": vars(metadata),
                    "rights_statements": rows[0]["rights"],
                    "source_url": rows[0]["document_url"],
                    "source_api_urls": {
                        "metadata": f"https://gallica.bnf.fr/services/OAIRecord?ark={spec['ark']}",
                        "pagination": f"https://gallica.bnf.fr/services/Pagination?ark={spec['ark']}",
                        "alto": rows[0]["alto_url"],
                    },
                    "total_physical_pages": total,
                    "successfully_retrieved_pages": len(rows),
                    "failed_pages": [],
                    "included_count": len(included),
                    "excluded_count": len(excluded),
                    "included_pages": [p["physical_page"] for p in included],
                    "excluded_pages": excluded,
                    "classification_counts": dict(
                        Counter(a["category"] for a in annotations["pages"])
                    ),
                    "quality_flags": dict(
                        Counter(f for r in rows for f in quality_flags(r["raw_text"]))
                    ),
                    "index_quality_flags": dict(
                        Counter(f for r in included for f in r["quality_flags"])
                    ),
                    "archival_cleaning_version": CLEANING_VERSION,
                    "index_normalization_version": INDEX_NORMALIZATION_VERSION,
                    "input_sha256": spec["input_sha256"],
                    "full_index_gate": gate,
                    "header_footer_removal": removals,
                    "archival_jsonl_sha256": archive_hash,
                    "raw_content_sha256": text_aggregate_sha256(rows, "raw_text"),
                    "archival_cleaned_content_sha256": text_aggregate_sha256(rows, "cleaned_text"),
                    "index_text_sha256": text_aggregate_sha256(included, "index_text"),
                    "archival_content_sha256": jsonl_hash(content),
                    "retrieval_content_sha256": jsonl_hash(included),
                    "retrieved_at": {
                        "first": min(r["retrieved_at"] for r in rows),
                        "last": max(r["retrieved_at"] for r in rows),
                    },
                    "page_provenance": [
                        {
                            "physical_page": r["physical_page"],
                            "alto_sha256": r["alto_sha256"],
                            "retrieved_at": r["retrieved_at"],
                            "scan_sha256": scans["pages"][str(r["physical_page"])]["sha256"],
                        }
                        for r in rows
                    ],
                    "perspective_source_type": spec["perspective_source_type"],
                    "limitations": spec["limitations"],
                }
            )
    archives.sort(key=lambda p: (p["document_ark"], p["physical_page"]))
    indexes.sort(key=lambda p: (p["document_ark"], p["physical_page"]))
    payloads["archival_content_v2_1.jsonl"] = export_bytes(archives)
    payloads["retrieval_content_v2_1.jsonl"] = export_bytes(indexes)
    manifest = {
        "schema_version": "2.1",
        "status": "locked",
        "policy_version": INDEX_POLICY_VERSION,
        "description": (
            "Bounded corpus of French published perspectives on Tunisia during the colonial "
            "period; not balanced historical coverage."
        ),
        "archival_cleaning_version": CLEANING_VERSION,
        "index_normalization_version": INDEX_NORMALIZATION_VERSION,
        "normalization_policy": policy_metadata(),
        "dependency_lock_sha256": file_hash(Path("uv.lock")),
        "plan_sha256": file_hash(plan_path),
        "implementation_sha256": {
            name: file_hash(Path(__file__).with_name(name))
            for name in [
                "text_cleaning.py",
                "index_normalization.py",
                "indexing.py",
                "index_quality.py",
                "pilot_validation_v2.py",
                "corpus_lock_v2_1.py",
            ]
        },
        "bundle": plan["bundle"],
        "documents": documents,
        "total_physical_pages": len(archives),
        "total_indexable_prose_pages": len(indexes),
        "archival_corpus_sha256": jsonl_hash(archives),
        "retrieval_view_sha256": jsonl_hash(indexes),
        "outputs": {
            name: {"sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body)}
            for name, body in sorted(payloads.items())
        },
        "reuse_caveat": (
            "Catalogue rights metadata is not independent clearance. Preserve BnF/Gallica "
            "attribution and ARK/page citations; verify applicable reuse terms before "
            "redistribution. Full text remains local and ignored by git."
        ),
        "hash_method": (
            "UTF-8 sorted-key compact JSON objects, one LF per physical page/decision; SHA-256. "
            "Original archival records, evidence and transport provenance are preserved."
        ),
    }
    return manifest, payloads


def _fsync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def publish_lock(manifest_path: Path, manifest: dict[str, Any], payloads: dict[str, bytes]) -> None:
    """Publish all exports before the exclusive atomic official-manifest commit point."""
    bundle = Path(manifest["bundle"])
    if manifest_path.exists() or bundle.exists():
        raise GallicaError("Manifest/export bundle already exists; refusing replacement")
    bundle.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".lock-v2_1-", dir=bundle.parent))
    moved = False
    committed = False
    try:
        for name, body in payloads.items():
            relative = Path(name)
            if relative.is_absolute() or ".." in relative.parts:
                raise GallicaError("Unsafe bundle output path")
            atomic_write(staging / relative, body)
        manifest_bytes = yaml.safe_dump(manifest, allow_unicode=True, sort_keys=False).encode()
        atomic_write(staging / "manifest.yaml", manifest_bytes)
        os.rename(staging, bundle)
        moved = True
        _fsync_directory(bundle.parent)
        # Atomic, exclusive, real file (not a symlink); never overwrite an existing lock.
        os.link(bundle / "manifest.yaml", manifest_path)
        committed = True
        _fsync_directory(manifest_path.parent)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
        if moved and not committed:
            shutil.rmtree(bundle)


def lock_corpus_v2_1(
    plan: Path, manifest_path: Path, *, cache: Path = Path(".cache/gallica")
) -> dict[str, Any]:
    if manifest_path.exists():
        raise GallicaError("Manifest already exists; verify it without rewriting")
    manifest, payloads = prepare_lock(plan, cache)
    manifest["locked_at"] = datetime.now(UTC).isoformat()
    publish_lock(manifest_path, manifest, payloads)
    return manifest


def verify_corpus_v2_1(
    plan: Path, manifest_path: Path, *, cache: Path = Path(".cache/gallica")
) -> dict[str, Any]:
    """Read-only replay of input provenance, dependency, decisions, gates and all exports."""
    manifest = yaml.safe_load(manifest_path.read_text())
    expected, payloads = prepare_lock(plan, cache)
    if {k: v for k, v in manifest.items() if k != "locked_at"} != expected:
        raise GallicaError("Locked manifest differs from offline recomputation")
    bundle = Path(manifest["bundle"])
    if (bundle / "manifest.yaml").read_bytes() != manifest_path.read_bytes():
        raise GallicaError("Bundle manifest mismatch")
    for name, body in payloads.items():
        if (bundle / name).read_bytes() != body:
            raise GallicaError(f"Locked export mismatch: {name}")
    return {
        "verified": True,
        "physical_pages": manifest["total_physical_pages"],
        "indexable_prose_pages": manifest["total_indexable_prose_pages"],
        "archival_corpus_sha256": manifest["archival_corpus_sha256"],
        "retrieval_view_sha256": manifest["retrieval_view_sha256"],
        "manifest_file_sha256": file_hash(manifest_path),
    }
