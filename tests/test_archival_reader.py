import hashlib
import json
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

from tunisian_archives.archival_reader import Archive, highlight, page_search
from tunisian_archives.bm25 import BM25
from tunisian_archives.corpus import encoded
from tunisian_archives.webapp import create_app


def test_aggregation_best_score_ids_stable_pagination_and_filter():
    chunks = [
        dict(chunk_id=f"c{i:03}", text="impôt agriculture", document_ark="book", physical_page=i)
        for i in range(1, 23)
    ]
    chunks += [dict(chunk_id="extra", text="impôt impôt", document_ark="book", physical_page=1)]
    engine = BM25(chunks)
    pages = page_search(engine, "impôt")
    assert len(pages["results"]) == 10 and pages["total"] == 22
    first = next(p for p in pages["results"] if p["physical_page"] == 1)
    expected = [h for h in engine.search("impôt", 100) if h["physical_page"] == 1]
    assert first["score"] == max(h["score"] for h in expected)
    assert set(first["matching_chunk_ids"]) == {"c001", "extra"}
    second = page_search(engine, "impôt", page=2)
    assert second == page_search(engine, "impôt", page=2)
    assert not {p["physical_page"] for p in pages["results"]} & {
        p["physical_page"] for p in second["results"]
    }
    assert pages["next"] == 2 and second["previous"] == 1
    assert page_search(engine, "impôt", ark="elsewhere")["total"] == 0


def test_highlight_escapes_source_and_query_and_matches_accents():
    rendered = str(highlight("<script>alert(1)</script> impôt & taxe", "<img>impots"))
    assert "<script>" not in rendered and "&lt;script&gt;" in rendered
    assert "<mark>impôt</mark>" in rendered and "&amp;" in rendered
    assert "<img>" not in rendered


@pytest.fixture
def reader_app(tmp_path):
    ark = "synthetic"
    canonical = []
    indexed = []
    for number in [1, 2, 3]:
        common = dict(
            document_ark=ark,
            physical_page=number,
            printed_page_label=None if number == 1 else str(number + 7),
            title="A complete synthetic title",
            authors=["Synthetic Author"],
            publication_year=1887,
            source_url=f"https://gallica.bnf.fr/ark:/12148/{ark}/f{number}",
        )
        canonical.append(
            {
                **common,
                "raw_text": ""
                if number == 1
                else f"Original full OCR page {number}. FINAL_RAW_LINE",
                "cleaned_text": "historical unchanged",
                "classification": "front_matter" if number == 1 else "body_prose",
            }
        )
        if number > 1:
            indexed.append(
                {
                    **common,
                    "index_text": (
                        f"Transcription canonique intégrale page {number}. "
                        "impôt. FINAL_CANONICAL_LINE"
                    ),
                    "quality_flags": [],
                    "normalization_decisions": [],
                }
            )
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    outputs = {}
    digests = []
    for name, rows in [("archive.jsonl", canonical), ("index.jsonl", indexed)]:
        body = b"".join(encoded(p) + b"\n" for p in rows)
        (bundle / name).write_bytes(body)
        digest = hashlib.sha256(body).hexdigest()
        outputs[name] = {"sha256": digest}
        digests.append(digest)
    image = tmp_path / "scan.body"
    image.write_bytes(b"synthetic JPEG bytes")
    scans = tmp_path / "synthetic_scan_provenance_v2.json"
    scans.write_text(
        json.dumps(
            {
                "ark": ark,
                "pages": {
                    "1": {
                        "cache_body": str(image),
                        "sha256": hashlib.sha256(image.read_bytes()).hexdigest(),
                    }
                },
            }
        )
    )
    doc = {
        "gallica_ark": ark,
        "catalogue_metadata": {
            "title": "A complete synthetic title",
            "authors": ["Synthetic Author"],
            "publication_year": 1887,
        },
        "included_pages": [2, 3],
        "total_physical_pages": 3,
        "included_count": 2,
        "excluded_pages": [{"physical_page": 1, "reason": "Confirmed cover", "subtype": "cover"}],
        "perspective_source_type": "Synthetic source description",
        "limitations": "Synthetic only",
        "input_sha256": {str(scans): hashlib.sha256(scans.read_bytes()).hexdigest()},
    }
    m = {
        "status": "locked",
        "bundle": str(bundle),
        "archival_corpus_sha256": digests[0],
        "retrieval_view_sha256": digests[1],
        "total_physical_pages": 3,
        "documents": [doc],
        "outputs": outputs,
    }
    manifest = tmp_path / "manifest.yaml"
    manifest.write_text(yaml.safe_dump(m))
    archive = Archive(manifest)
    chunks = [
        {
            **p,
            "chunk_id": f"chunk{n}",
            "text": "impôt partial search snippet",
            "char_start": 0,
            "char_end": 20,
            "normalization_warnings": [],
            "warning_flags": [],
        }
        for n, p in enumerate(indexed)
    ]
    chunks.append({**chunks[0], "chunk_id": "another-chunk"})
    engine = BM25(
        chunks,
        {
            "page_count": 2,
            "corpus_summary": [
                {
                    "ark": ark,
                    "title": doc["catalogue_metadata"]["title"],
                    "year": 1887,
                    "physical_pages": 3,
                    "indexable_pages": 2,
                }
            ],
        },
    )
    with TestClient(create_app(engine, archive=archive)) as client:
        yield client, archive, image


def test_reader_uses_complete_canonical_records_and_raw_toggle(reader_app):
    client, archive, _ = reader_app
    html = client.get("/documents/synthetic/pages/2", params={"q": "impots"}).text
    assert "FINAL_CANONICAL_LINE" in html and "partial search snippet" not in html
    assert "<mark>impôt</mark>" in html
    assert "Physical page 2" in html and "Printed page 9" in html
    assert "FINAL_RAW_LINE" in client.get("/documents/synthetic/pages/2?text=raw").text
    assert archive.page("synthetic", 2)["raw_text"].endswith("FINAL_RAW_LINE")


def test_physical_navigation_excluded_page_and_query_state(reader_app):
    client, archive, _ = reader_app
    assert archive.navigation("synthetic", 1) == (None, 2)
    assert archive.navigation("synthetic", 2) == (1, 3)
    assert archive.navigation("synthetic", 3) == (2, None)
    cover = client.get("/documents/synthetic/pages/1?q=imp%C3%B4t").text
    assert "Not indexed for retrieval" in cover and "archival page is present" in cover
    assert "No OCR text is available" in cover
    assert "/pages/2?" in cover and "q=imp%C3%B4t" in cover
    assert "Last physical page" in client.get("/documents/synthetic/pages/3").text


def test_document_view_metadata_browse_and_current_hits(reader_app):
    client, _, _ = reader_app
    html = client.get("/documents/synthetic?q=imp%C3%B4t").text
    assert "Synthetic Author" in html and "1887" in html
    assert "3 physical pages" in html and "2 indexable prose pages" in html
    assert "Synthetic source description" in html and "Start reading" in html
    assert "Search hits in this document" in html
    filtered = client.get("/documents/synthetic?browse=1").text
    assert "Physical 1" in filtered and "Physical 2" not in filtered


@pytest.mark.parametrize(
    "url",
    [
        "/documents/absent",
        "/documents/absent/pages/1",
        "/documents/synthetic/pages/0",
        "/documents/synthetic/pages/4",
        "/documents/synthetic/pages/4/scan",
    ],
)
def test_document_page_404s(reader_app, url):
    assert reader_app[0].get(url).status_code == 404


def test_scan_cache_fallback_and_graceful_error_markup(reader_app):
    client, _, image = reader_app
    assert client.get("/documents/synthetic/pages/1/scan").content == image.read_bytes()
    image.unlink()
    fallback = client.get("/documents/synthetic/pages/1/scan", follow_redirects=False)
    assert fallback.status_code == 307
    assert (
        fallback.headers["location"]
        == "https://gallica.bnf.fr/iiif/ark:/12148/synthetic/f1/full/256,/0/native.jpg"
    )
    html = client.get("/documents/synthetic/pages/1?mode=scan").text
    assert "Image unavailable" in html and "data-unavailable" in html
    assert "transcription-panel" not in html
    text = client.get("/documents/synthetic/pages/2?mode=transcription").text
    assert 'class="page-scan"' not in text and "FINAL_CANONICAL_LINE" in text


def test_new_page_api_and_legacy_chunk_api_compatibility(reader_app):
    client, _, _ = reader_app
    old = client.get("/api/search?q=impot").json()
    new = client.get("/api/pages/search?q=impot&limit=10").json()
    assert len(old["results"]) == 3 and len(new["results"]) == 2
    assert new["limit"] == 10 and new["total"] == 2
    html = client.get("/?q=impot").text
    assert html.count('class="result compact"') == 2
    assert "Read this page" in html and "View original on Gallica" in html
    assert '<option value="50"' not in html
    assert "Technical details" in html


def test_all_625_archival_pages_and_protected_artifacts():
    path = Path("data/corpus_manifest.yaml")
    if not path.exists() or not Path(yaml.safe_load(path.read_text())["bundle"]).exists():
        pytest.skip("Local ignored corpus absent; never download during tests")
    archive = Archive(path)
    assert len(archive.pages) == 625
    assert sum(p["indexable"] for p in archive.pages.values()) == 542
    assert archive.page("bpt6k112791m", 1)["indexable"] is False
    assert archive.page_numbers("bpt6k4802281g") == list(range(1, 227))
    expected = json.loads(Path("tests/fixtures/phase2a1_protected_hashes.json").read_text())
    for name, digest in expected.items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest


@pytest.mark.parametrize("snapshot_present", [False, True])
def test_historical_verification_refuses_missing_or_changed_dependency_snapshot(
    tmp_path, monkeypatch, snapshot_present
):
    from tunisian_archives.gallica import GallicaError
    from tunisian_archives.phase1_compat import verify_historical_corpus

    monkeypatch.chdir(tmp_path)
    Path("uv.lock").write_bytes(b"current app dependencies")
    manifest = Path("manifest.yaml")
    manifest.write_text(
        yaml.safe_dump({"dependency_lock_sha256": hashlib.sha256(b"original lock").hexdigest()})
    )
    if snapshot_present:
        snapshot = Path("data/provenance/phase1_uv.lock")
        snapshot.parent.mkdir(parents=True)
        snapshot.write_bytes(b"incorrect old lock")
    with pytest.raises(GallicaError, match="snapshot is missing or changed"):
        verify_historical_corpus(Path("plan.yaml"), manifest)
    assert Path("uv.lock").read_bytes() == b"current app dependencies"
