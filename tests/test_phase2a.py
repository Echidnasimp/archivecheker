import copy
import json
import math
from collections import Counter
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

from tunisian_archives.bm25 import BM25, tokens
from tunisian_archives.chunking import (
    build_chunks,
    chunk_page,
    load_chunks,
    load_retrieval,
    sha256,
)
from tunisian_archives.corpus import encoded
from tunisian_archives.evaluation import metrics, validate_questions
from tunisian_archives.webapp import create_app


def page(number=1, ark="synthetic", text=None):
    return {
        "document_ark": ark,
        "physical_page": number,
        "printed_page_label": str(number + 9),
        "title": "Synthetic title",
        "authors": ["Synthetic author"],
        "publication_year": 1887,
        "source_url": f"https://gallica.bnf.fr/ark:/12148/{ark}/f{number}",
        "archival_cleaning_version": "1br.3",
        "index_normalization_version": "1br.index4",
        "indexable": True,
        "category": "body_prose",
        "quality_flags": [],
        "normalization_decisions": [],
        "index_text": text
        if text is not None
        else "Une phrase sur les impôts et les cultures. " * 100,
    }


@pytest.fixture
def source(tmp_path):
    pages = [page(), page(2, text="Une courte page indexable. " * 6)]
    payload = b"".join(encoded(p) + b"\n" for p in pages)
    bundle = tmp_path / "immutable"
    (bundle / "custom").mkdir(parents=True)
    (bundle / "custom/approved_pages.jsonl").write_bytes(payload)
    manifest = {
        "status": "locked",
        "bundle": str(bundle),
        "retrieval_view_sha256": sha256(payload),
        "outputs": {"custom/approved_pages.jsonl": {"sha256": sha256(payload)}},
        "total_indexable_prose_pages": 2,
        "archival_cleaning_version": "1br.3",
        "index_normalization_version": "1br.index4",
        "documents": [
            {
                "gallica_ark": "synthetic",
                "included_pages": [1, 2],
                "total_physical_pages": 3,
                "included_count": 2,
                "catalogue_metadata": {"title": "Synthetic title", "publication_year": 1887},
                "full_index_gate": {"passed": True},
            }
        ],
    }
    path = tmp_path / "manifest.yaml"
    path.write_text(yaml.safe_dump(manifest))
    return path, pages, bundle


def test_boundaries_overlap_exact_offsets_and_stable_ids():
    p = page()
    before = copy.deepcopy(p)
    chunks = chunk_page(p, "a" * 64)
    assert len(chunks) > 1
    assert p == before
    assert chunks == chunk_page(p, "a" * 64)
    covered = set()
    for c in chunks:
        assert c["text"] == p["index_text"][c["char_start"] : c["char_end"]]
        assert c["word_count"] <= 350
        assert c["source_url"] == p["source_url"]
        assert c["manifest_sha256"] == "a" * 64
        covered.update(range(c["char_start"], c["char_end"]))
    assert covered == set(range(len(p["index_text"])))
    assert all(
        b["word_start"] == a["word_end"] - 30 for a, b in zip(chunks, chunks[1:], strict=False)
    )
    changed = {**p, "document_ark": "other"}
    assert chunk_page(changed, "a" * 64)[0]["chunk_id"] != chunks[0]["chunk_id"]
    changed = {**p, "index_text": p["index_text"].replace("impôts", "taxes", 1)}
    assert chunk_page(changed, "a" * 64)[0]["chunk_id"] != chunks[0]["chunk_id"]


def test_paragraph_boundaries_preferred_and_short_pages_retained():
    p = page(text="mot " * 280 + "\n\n" + "suite " * 420)
    assert chunk_page(p, "a" * 64)[0]["word_end"] == 280
    short = page(text="Texte indexable court. " * 8)
    assert len(chunk_page(short, "a" * 64)) == 1
    assert chunk_page(short, "a" * 64)[0]["text"] == short["index_text"]


def test_warning_mapping_is_local_or_explicitly_conservative():
    p = page(text="impôt sur-tout. " + "texte " * 700)
    p["normalization_decisions"] = [
        {
            "decision_id": "example",
            "result": "sur-tout",
            "category": "unresolved",
            "unresolved": True,
        },
    ]
    chunks = chunk_page(p, "a" * 64)
    assert chunks[0]["normalization_warnings"][0]["reviewed"]
    assert "reviewed_unresolved_hyphenation" in chunks[0]["warning_flags"]
    assert not chunks[-1]["normalization_warnings"]
    p["normalization_decisions"][0]["result"] = "absent-source-fragment"
    assert all(
        c["normalization_warnings"][0]["mapping_scope"] == "page_fallback"
        for c in chunk_page(p, "a" * 64)
    )


def test_build_twice_uses_manifest_selected_path_and_is_byte_identical(source, tmp_path):
    manifest, pages, bundle = source
    before = (bundle / "custom/approved_pages.jsonl").read_bytes()
    out = tmp_path / "chunks"
    build_chunks(manifest, out)
    first = {p.name: p.read_bytes() for p in out.iterdir()}
    build_chunks(manifest, out)
    assert first == {p.name: p.read_bytes() for p in out.iterdir()}
    assert (bundle / "custom/approved_pages.jsonl").read_bytes() == before
    chunks, metadata = load_chunks(out, manifest)
    assert metadata["page_count"] == 2
    assert {(c["document_ark"], c["physical_page"]) for c in chunks} == {
        ("synthetic", 1),
        ("synthetic", 2),
    }
    assert all(c["text"] in pages[c["physical_page"] - 1]["index_text"] for c in chunks)


def test_source_and_chunk_tampering_refused(source, tmp_path):
    manifest, _, bundle = source
    out = tmp_path / "chunks"
    build_chunks(manifest, out)
    (out / "chunks.jsonl").write_text("tampered")
    with pytest.raises(ValueError, match="hash mismatch"):
        load_chunks(out, manifest)
    (bundle / "custom/approved_pages.jsonl").write_bytes(b"changed source")
    with pytest.raises(ValueError, match="export hash mismatch"):
        load_retrieval(manifest)


def test_french_tokenization_and_bm25_relevance_ties():
    assert tokens("L’impôt et les impôts") == ["impot", "impot"]
    assert tokens("œuvre") == ["oeuvre"]
    assert tokens("العامل التونسي")
    rows = [
        {"chunk_id": "z", "text": "impôt culture"},
        {"chunk_id": "a", "text": "impôt culture"},
        {"chunk_id": "b", "text": "chemins ports"},
    ]
    engine = BM25(rows)
    assert [r["chunk_id"] for r in engine.search("impôts")] == ["a", "z"]
    assert engine.search("impôts") == engine.search("impôts")
    assert engine.search("العمال") == []
    assert engine.search("le et la") == []
    assert engine.search("ports")[0]["chunk_id"] == "b"


def test_page_metrics_deduplicate_chunk_hits_and_handle_no_results():
    r = metrics(["x", "a", "a", "b"], {"a", "b"})
    assert r["recall@1"] == 0 and r["recall@5"] == 1
    assert r["mrr"] == 0.5
    assert r["ndcg@10"] == pytest.approx(
        (1 / math.log2(3) + 1 / math.log2(4)) / (1 + 1 / math.log2(3))
    )
    assert metrics([], {"a"})["zero_result_rate"] == 1
    assert metrics([], {"a"})["mrr"] == 0
    with pytest.raises(ValueError):
        metrics([], set())


@pytest.fixture
def client():
    p = page(text="Le salaire reste sur-tout incertain. Impôt et agriculture. " * 5)
    p["normalization_decisions"] = [
        {"decision_id": "one", "result": "sur-tout", "category": "unresolved", "unresolved": True}
    ]
    chunks = chunk_page(p, "a" * 64)
    metadata = {
        "page_count": 1,
        "manifest_sha256": "a" * 64,
        "chunks_sha256": "b" * 64,
        "corpus_summary": [
            {
                "ark": "synthetic",
                "title": "Synthetic title",
                "year": 1887,
                "physical_pages": 1,
                "indexable_pages": 1,
            }
        ],
    }
    with TestClient(create_app(BM25(chunks, metadata))) as c:
        yield c


@pytest.mark.parametrize(
    "query",
    [
        "",
        "?q=",
        "?q=%20%20",
        "?q=test&limit=0",
        "?q=test&limit=51",
        "?q=test&limit=word",
        "?q=" + ("x" * 501),
    ],
)
def test_api_validation(client, query):
    assert client.get("/api/search" + query).status_code == 422


def test_health_json_results_and_ui_are_locally_usable(client):
    health = client.get("/health")
    assert health.status_code == 200 and health.json()["engine"] == "BM25"
    result = client.get("/api/search", params={"q": "impôts", "limit": 5}).json()["results"][0]
    assert result["physical_page"] == 1 and result["printed_page_label"] == "10"
    assert result["source_url"].endswith("/f1") and result["score"] > 0
    assert result["normalization_warnings"][0]["reviewed"]
    landing = client.get("/").text
    assert "Tunisian Archives Explorer" in landing and "Synthetic title" in landing
    html = client.get("/", params={"q": "impôts"}).text
    assert "Physical page 1" in html and "Printed page 10" in html
    assert "Reviewed OCR/normalization uncertainty" in html
    assert "not generated historical answers" in html
    assert "/f1" in html
    assert client.get("/static/style.css").status_code == 200


def test_ui_escapes_query_and_has_zero_result_message(client):
    html = client.get("/", params={"q": "<script>alert(1)</script>"}).text
    assert "<script>" not in html and "&lt;script&gt;" in html
    assert "No lexical matches" in html
    assert client.get("/api/search", params={"q": "العامل"}).json()["count"] == 0


def local_corpus():
    manifest = Path("data/corpus_manifest.yaml")
    if not manifest.exists():
        pytest.skip("Local locked corpus is absent; unit tests never download data")
    m = yaml.safe_load(manifest.read_text())
    if not Path(m["bundle"]).exists():
        pytest.skip("Ignored full corpus is local-only; no network access is attempted")
    return manifest


def test_actual_corpus_all_542_pages_and_citations(tmp_path):
    manifest = local_corpus()
    m, pages, _ = load_retrieval(manifest)
    out = tmp_path / "derived"
    build_chunks(manifest, out)
    first = {p.name: p.read_bytes() for p in out.iterdir()}
    build_chunks(manifest, out)
    assert first == {p.name: p.read_bytes() for p in out.iterdir()}
    chunks, _ = load_chunks(out, manifest)
    assert len(pages) == 542 and len(m["documents"]) == 3
    assert len({(c["document_ark"], c["physical_page"]) for c in chunks}) == 542
    by_page = {(p["document_ark"], p["physical_page"]): p for p in pages}
    for c in chunks:
        p = by_page[c["document_ark"], c["physical_page"]]
        assert c["text"] == p["index_text"][c["char_start"] : c["char_end"]]
        assert c["source_url"] == p["source_url"]
        assert c["title"] == p["title"] and c["printed_page_label"] == p["printed_page_label"]
    assert (
        sha256(manifest.read_bytes())
        == "9f9826d8b9ff47f98a5b75aab6127b903db763dec04c93faef8a3c09f8fa557a"
    )


def test_actual_draft_labels_are_source_bound_and_balanced_by_count():
    manifest = local_corpus()
    dataset = json.loads(Path("data/evaluation/questions_v1.json").read_text())
    validate_questions(dataset, manifest)
    qs = dataset["questions"]
    assert len(qs) == 30
    assert Counter(q["language"] for q in qs) == {"fr": 18, "en": 6, "ar": 6}
    assert sorted(Counter(q["document_ark"] for q in qs).values()) == [10, 10, 10]
    for ark in {q["document_ark"] for q in qs}:
        ns = sorted(q["physical_page"] for q in qs if q["document_ark"] == ark)
        assert len(set(ns)) == 10 and ns[-1] - ns[0] > 100
    dataset["questions"][0]["supporting_excerpt"] = "Invented text"
    with pytest.raises(ValueError, match="not bound"):
        validate_questions(dataset, manifest)
