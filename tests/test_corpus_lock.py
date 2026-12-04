import copy

import pytest

from tunisian_archives.corpus_lock import archival_content, document_manifest, jsonl_hash
from tunisian_archives.gallica import GallicaError
from tunisian_archives.indexing import create_index_view
from tunisian_archives.text_cleaning import CLEANING_VERSION


def fixture():
    rows = [
        {
            "document_ark": "test123",
            "physical_page": n,
            "printed_page_label": str(n),
            "source_url": f"https://gallica.bnf.fr/ark:/12148/test123/f{n}",
            "title": "Synthetic source",
            "authors": ["Synthetic author"],
            "publication_year": 1900,
            "rights": ["TEST ONLY"],
            "raw_text": "prose " * 100,
            "cleaned_text": "prose " * 100,
            "cleaning_version": CLEANING_VERSION,
            "alto_sha256": "a" * 64,
            "retrieved_at": "2026-12-01T10:00:00+00:00",
            "quality_flags": [],
        }
        for n in range(1, 11)
    ]
    ann = {
        "ark": "test123",
        "corpus_sha256": jsonl_hash(rows),
        "pages": [
            {
                "physical_page": n,
                "category": "body_prose",
                "justification": "Synthetic scan evidence",
            }
            for n in range(1, 11)
        ],
    }
    approved = {"ark": "test123", "corpus_sha256": jsonl_hash(rows), "rules": []}
    included, excluded, _ = create_index_view(rows, ann, approved)
    review = {
        "corpus_sha256": jsonl_hash(rows),
        "systematic_unreadable_prose": False,
        "reading_order_pass": True,
        "hyphenation_pass": True,
        "prose_checks": [
            {"physical_page": n, "readable": True, "reading_order_ok": True} for n in range(1, 11)
        ],
    }
    return rows, ann, included, excluded, review


def test_manifest_contains_counts_versions_hashes_and_exact_rights():
    rows, _, included, excluded, review = fixture()
    result = document_manifest(
        "synthetic-id", rows, included, excluded, {"title": "Synthetic"}, 10, review
    )
    assert result["corpus_id"] == "synthetic-id"
    assert result["successfully_retrieved_pages"] == 10
    assert result["rights_statements"] == ["TEST ONLY"]
    assert result["included_pages"] == list(range(1, 11))
    assert result["failed_pages"] == []
    assert len(result["raw_content_aggregate_sha256"]) == 64


def test_canonical_content_hash_ignores_only_observation_time():
    rows, ann, _, _, _ = fixture()
    changed = copy.deepcopy(rows)
    changed[0]["retrieved_at"] = "2026-12-02T10:00:00+00:00"
    assert jsonl_hash(archival_content(rows, ann)) == jsonl_hash(archival_content(changed, ann))
    changed[0]["raw_text"] = "changed source words"
    assert jsonl_hash(archival_content(rows, ann)) != jsonl_hash(archival_content(changed, ann))


def test_incomplete_or_unreadable_archive_is_not_lockable():
    rows, _, included, excluded, review = fixture()
    with pytest.raises(GallicaError, match="incomplete"):
        document_manifest("synthetic-id", rows[:-1], included, excluded, {}, 10, review)
    review["systematic_unreadable_prose"] = True
    with pytest.raises(GallicaError, match="unreadable"):
        document_manifest("synthetic-id", rows, included, excluded, {}, 10, review)


def test_lock_refuses_to_overwrite_an_existing_manifest(tmp_path):
    from tunisian_archives.corpus_lock import lock_corpus

    manifest = tmp_path / "manifest.yaml"
    original = b"status: locked\nexisting_evidence: preserve\n"
    manifest.write_bytes(original)
    with pytest.raises(GallicaError, match="already exists"):
        lock_corpus(tmp_path / "not-even-read.yaml", manifest)
    assert manifest.read_bytes() == original
