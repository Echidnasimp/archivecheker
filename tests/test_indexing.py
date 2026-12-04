import copy
import hashlib

import pytest

from tunisian_archives.corpus import encoded
from tunisian_archives.gallica import GallicaError
from tunisian_archives.indexing import create_index_view, text_aggregate_sha256


def pages():
    return [
        {
            "document_ark": "test123",
            "physical_page": n,
            "printed_page_label": str(n),
            "title": "Synthetic source",
            "authors": ["Synthetic author"],
            "publication_year": 1900,
            "source_url": f"https://gallica.bnf.fr/ark:/12148/test123/f{n}",
            "alto_sha256": "a" * 64,
            "raw_text": f"LA TUNISIE\n- {n} -\n"
            + "Une phrase ordinaire reste dans le corps du texte.\n" * 12,
            "cleaned_text": "Historical cleaned evidence must not change.",
            "quality_flags": [],
        }
        for n in range(1, 7)
    ]


def evidence(rows):
    common = {
        "ark": "test123",
        "corpus_sha256": hashlib.sha256(b"".join(encoded(p) + b"\n" for p in rows)).hexdigest(),
    }
    annotations = {
        **common,
        "pages": [
            {
                "physical_page": p["physical_page"],
                "category": "body_prose",
                "justification": "Synthetic prose evidence",
            }
            for p in rows
        ],
    }
    approvals = {
        **common,
        "rules": [
            {
                "id": "title",
                "approved": True,
                "position": "top",
                "text": "LA TUNISIE",
                "kind": "text",
                "reviewed_pages": [1, 4],
                "reason": "Synthetic scan-confirmed running title",
            },
            {
                "id": "folio",
                "approved": True,
                "position": "top",
                "kind": "page_number",
                "reviewed_pages": [1, 4],
                "reason": "Synthetic scan-confirmed folio",
            },
        ],
    }
    return annotations, approvals


def test_approved_running_headers_and_printed_numbers_removed_without_mutation():
    rows = pages()
    before = copy.deepcopy(rows)
    ann, rules = evidence(rows)
    included, excluded, stats = create_index_view(rows, ann, rules)
    assert rows == before
    assert not excluded
    assert stats["removed_lines"] == {"title": 6, "folio": 6}
    assert included[0]["index_text"].startswith("Une phrase ordinaire")
    assert included[0]["removed_lines"][0]["text"] == "LA TUNISIE"
    assert included[0]["removed_lines"][1]["text"] == "- 1 -"
    assert create_index_view(rows, ann, rules) == (included, excluded, stats)


def test_frequent_body_prose_and_unapproved_lines_are_retained():
    rows = pages()
    ann, rules = evidence(rows)
    rules["rules"].append(
        {
            "id": "bad-prose",
            "approved": True,
            "kind": "text",
            "position": "bottom",
            "text": "Une phrase ordinaire reste dans le corps du texte.",
            "reviewed_pages": [1, 4],
            "reason": "Incorrect synthetic approval",
        }
    )
    included, _, stats = create_index_view(rows, ann, rules)
    assert "bad-prose" in stats["ignored_approval_rules"]
    assert all(p["index_text"].count("Une phrase ordinaire") == 12 for p in included)
    rules["rules"] = []
    assert create_index_view(rows, ann, rules)[0][0]["index_text"].startswith("LA TUNISIE")


def test_wrong_document_approval_fails():
    rows = pages()
    ann, rules = evidence(rows)
    rules["ark"] = "other456"
    with pytest.raises(GallicaError, match="not bound"):
        create_index_view(rows, ann, rules)


def test_nonprose_pages_excluded_with_reason_and_no_archival_change():
    rows = pages()
    ann, rules = evidence(rows)
    ann["pages"][0].update(category="illustration_or_caption", justification="Synthetic plate scan")
    included, excluded, _ = create_index_view(rows, ann, rules)
    assert len(included) == 5
    assert excluded[0]["physical_page"] == 1
    assert excluded[0]["reason"] == "Synthetic plate scan"
    assert not excluded[0]["indexable"]


def test_aggregate_hashes_preserve_empty_pages_and_boundaries():
    first = [
        {"document_ark": "test123", "physical_page": 1, "raw_text": "ab"},
        {"document_ark": "test123", "physical_page": 2, "raw_text": "c"},
    ]
    second = [{**first[0], "raw_text": "a"}, {**first[1], "raw_text": "bc"}]
    assert text_aggregate_sha256(first, "raw_text") != text_aggregate_sha256(second, "raw_text")
    assert text_aggregate_sha256(first, "raw_text") == text_aggregate_sha256(
        first[::-1], "raw_text"
    )
    assert text_aggregate_sha256(first, "raw_text") != text_aggregate_sha256(
        first + [{"document_ark": "test123", "physical_page": 3, "raw_text": ""}], "raw_text"
    )


def test_approved_heading_in_middle_of_body_is_retained():
    rows = pages()
    for p in rows:
        p["raw_text"] = (
            f"LA TUNISIE\n- {p['physical_page']} -\n"
            + "Une ligne de prose assez longue.\n" * 6
            + "LA TUNISIE\n"
            + "Autre paragraphe substantiel.\n" * 6
        )
    ann, rules = evidence(rows)
    included, _, _ = create_index_view(rows, ann, rules)
    assert all(p["index_text"].count("LA TUNISIE") == 1 for p in included)
    assert all(
        len([r for r in p["removed_lines"] if r["text"] == "LA TUNISIE"]) == 1 for p in included
    )


def test_frequency_without_explicit_manual_approval_is_rejected():
    rows = pages()
    ann, rules = evidence(rows)
    rules["rules"][0]["approved"] = False
    with pytest.raises(GallicaError, match="explicitly manually approved"):
        create_index_view(rows, ann, rules)
