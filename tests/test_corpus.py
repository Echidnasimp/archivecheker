import hashlib
import json
from pathlib import Path
from unittest.mock import patch

import httpx
import pytest

from tunisian_archives.corpus import (
    ingest,
    inspect_pages,
    load_checkpoint,
    recommended_documents,
    seal,
    valid_checkpoint,
)
from tunisian_archives.gallica import GallicaClient, GallicaError
from tunisian_archives.storage import atomic_write

FIXTURES = Path(__file__).parent / "fixtures"


def transport_for(calls, *, interrupt=None, fail=None):
    def handler(request):
        calls.append(request)
        assert ".texteBrut" not in str(request.url)
        if request.url.path.endswith("OAIRecord"):
            return httpx.Response(200, content=(FIXTURES / "metadata.xml").read_bytes())
        if request.url.path.endswith("Pagination"):
            return httpx.Response(200, content=(FIXTURES / "pagination.xml").read_bytes())
        page = int(request.url.params["Deb"])
        if interrupt == page:
            raise KeyboardInterrupt
        if fail == page:
            return httpx.Response(403)
        return httpx.Response(200, content=(FIXTURES / "alto.xml").read_bytes())

    return httpx.MockTransport(handler)


def run_ingest(tmp_path, *, calls=None, interrupt=None, fail=None, maximum=None, offline=False):
    with GallicaClient(
        tmp_path / "cache",
        transport=transport_for(calls if calls is not None else [], interrupt=interrupt, fail=fail),
        interval=0,
        offline=offline,
    ) as client:
        return ingest(
            client,
            ["test123"],
            tmp_path / "output",
            tmp_path / "report.md",
            end_page=3,
            max_pages=maximum,
        )


def records(tmp_path):
    return [
        json.loads(line) for line in (tmp_path / "output/corpus.jsonl").read_text().splitlines()
    ]


def test_conversion_schema_and_provenance(tmp_path):
    run = run_ingest(tmp_path)
    pages = records(tmp_path)
    assert run["retrieved"] == 3
    assert len(pages) == 3
    first = pages[0]
    assert first["document_ark"] == "test123"
    assert first["source_url"] == "https://gallica.bnf.fr/ark:/12148/test123/f1"
    assert first["title"] == "Synthetic test title"
    assert first["authors"] == ["Test author"]
    assert first["publication_year"] == 1905
    assert first["printed_page_label"] is None
    assert pages[1]["printed_page_label"] == "i"
    assert pages[2]["printed_page_label"] == "1"
    assert first["raw_text"] == "La Tunisie\nhistoire -"
    assert first["cleaned_text"] == first["raw_text"]
    assert first["alto_sha256"] == hashlib.sha256((FIXTURES / "alto.xml").read_bytes()).hexdigest()
    assert first["retrieved_at"].endswith("+00:00")
    assert first["record_sha256"] == seal(first)["record_sha256"]
    assert "potential_repeated_header" in first["quality_flags"]
    assert "Raw:" in (tmp_path / "report.md").read_text()
    assert not list((tmp_path / "output").rglob("*.xml"))
    assert "TEST ONLY" in first["rights"][0]


def test_interrupt_and_resume_without_refetch(tmp_path):
    interrupted = run_ingest(tmp_path, interrupt=2)
    assert interrupted["interrupted"]
    assert len(records(tmp_path)) == 1
    original = records(tmp_path)[0]
    calls = []
    resumed = run_ingest(tmp_path, calls=calls)
    assert resumed["resumed"] == 1
    assert resumed["retrieved"] == 2
    assert len(records(tmp_path)) == 3
    assert [int(r.url.params["Deb"]) for r in calls] == [2, 3]
    assert records(tmp_path)[0]["retrieved_at"] == original["retrieved_at"]
    assert records(tmp_path)[0]["alto_sha256"] == original["alto_sha256"]
    assert run_ingest(tmp_path, offline=True)["resumed"] == 3


def test_corrupt_checkpoint_and_export_recovered_from_cache(tmp_path):
    run_ingest(tmp_path)
    checkpoint = tmp_path / "output/pages/test123/f000002.jsonl"
    checkpoint.write_text('{"partial":')
    (tmp_path / "output/corpus.jsonl").write_text("{bad export")
    (checkpoint.parent / ".abandoned.tmp").write_text("partial temporary data")
    calls = []
    run = run_ingest(tmp_path, calls=calls, offline=True)
    assert calls == []
    assert run["resumed"] == 2
    assert run["retrieved"] == 1
    assert run["quarantined"] == 1
    assert len(list(checkpoint.parent.glob("*.corrupt-*"))) == 1
    assert len(records(tmp_path)) == 3


def test_valid_pages_are_not_replaced_by_errors(tmp_path):
    run_ingest(tmp_path)
    before = (tmp_path / "output/pages/test123/f000001.jsonl").read_bytes()
    run = run_ingest(tmp_path, fail=1)
    assert run["resumed"] == 3
    assert (tmp_path / "output/pages/test123/f000001.jsonl").read_bytes() == before


def test_page_failure_is_not_blank_record(tmp_path):
    run = run_ingest(tmp_path, fail=2)
    assert run["retrieved"] == 2
    assert run["failures"][0]["physical_page"] == 2
    assert [p["physical_page"] for p in records(tmp_path)] == [1, 3]
    assert "HTTP 403" in (tmp_path / "report.md").read_text()
    resumed = run_ingest(tmp_path)
    assert resumed["resumed"] == 2
    assert resumed["retrieved"] == 1
    assert len(records(tmp_path)) == 3


def test_global_maximum_counts_resumed_pages(tmp_path):
    run = run_ingest(tmp_path, maximum=2)
    assert run["considered"] == 2
    assert len(records(tmp_path)) == 2
    run = run_ingest(tmp_path, maximum=2)
    assert run["resumed"] == 2
    assert run["retrieved"] == 0


def test_bad_provenance_not_accepted(tmp_path):
    run_ingest(tmp_path)
    checkpoint = tmp_path / "output/pages/test123/f000001.jsonl"
    page = load_checkpoint(checkpoint)
    page["alto_sha256"] = "0" * 64
    page = seal(page)
    with GallicaClient(tmp_path / "cache", offline=True) as client:
        assert not valid_checkpoint(client, page)
    checkpoint.write_bytes(json.dumps(page).encode() + b"\n")
    run = run_ingest(tmp_path, offline=True)
    assert run["quarantined"] == 1
    assert run["retrieved"] == 1


def test_atomic_replace_failure_preserves_previous_file(tmp_path):
    path = tmp_path / "page.jsonl"
    atomic_write(path, b"previous complete page\n")
    with patch("tunisian_archives.storage.os.replace", side_effect=OSError("simulated crash")):
        with pytest.raises(OSError, match="simulated crash"):
            atomic_write(path, b"new complete page\n")
    assert path.read_bytes() == b"previous complete page\n"
    assert not list(tmp_path.glob("*.tmp"))
    assert not list(tmp_path.glob(".*.tmp"))


def test_atomic_page_interruption_can_resume_from_cached_response(tmp_path):
    from tunisian_archives import corpus

    original = corpus.atomic_write

    def interrupted(path, content):
        if path.name == "f000002.jsonl":
            raise KeyboardInterrupt
        original(path, content)

    with patch("tunisian_archives.corpus.atomic_write", side_effect=interrupted):
        run = run_ingest(tmp_path)
    assert run["interrupted"]
    assert len(records(tmp_path)) == 1
    calls = []
    run = run_ingest(tmp_path, calls=calls)
    assert run["resumed"] == 1
    assert [r.url.params["Deb"] for r in calls] == ["3"]
    assert len(records(tmp_path)) == 3


def test_selection_requires_explicit_unbounded_permission(tmp_path):
    manifest = tmp_path / "manifest.yaml"
    manifest.write_text(
        "candidates:\n- ark: test123\n  decision: recommend\n- ark: other456\n  decision: reject\n"
    )
    with pytest.raises(GallicaError, match="Unbounded"):
        recommended_documents(manifest, None, False, None, None)
    assert recommended_documents(manifest, "test123", False, None, None) == ["test123"]
    assert recommended_documents(manifest, None, True, None, None) == ["test123"]
    assert recommended_documents(manifest, None, False, 60, None) == ["test123"]
    with pytest.raises(GallicaError, match="not marked"):
        recommended_documents(manifest, "other456", False, 60, None)
    with pytest.raises(GallicaError, match="not both"):
        recommended_documents(manifest, "test123", True, None, None)


def test_only_repeated_boundaries_flagged_never_removed(tmp_path):
    run_ingest(tmp_path)
    pages = records(tmp_path)
    output, stats = inspect_pages(pages)
    assert stats["flags"]["potential_repeated_header"] == 3
    assert output[0]["cleaned_text"].startswith("La Tunisie")


def test_attributed_processed_fixture():
    page = load_checkpoint(FIXTURES / "processed_page.jsonl")
    assert page["document_ark"] == "bpt6k112791m"
    assert page["physical_page"] == 1
    assert page["printed_page_label"] is None
    assert page["raw_text"] == "Couvertures supérieure et inférieure\nmanquantes."
    assert page["cleaned_text"] == page["raw_text"]
    assert page["quality_flags"] == ["very_short"]
    assert page["record_sha256"] == seal(page)["record_sha256"]
    assert clean_fixture_date(page["retrieved_at"])


def clean_fixture_date(value):
    from datetime import datetime

    return datetime.fromisoformat(value).utcoffset().total_seconds() == 0


def test_seed_copies_never_change_original_evidence(tmp_path):
    from tunisian_archives.corpus import seed_checkpoints

    run_ingest(tmp_path)
    source = tmp_path / "output"
    destination = tmp_path / "v2"
    baseline = {p.name: p.read_bytes() for p in (source / "pages/test123").glob("*.jsonl")}
    assert seed_checkpoints(source, destination, ["test123"]) == 3
    assert seed_checkpoints(source, destination, ["test123"]) == 0
    assert {p.name: p.read_bytes() for p in (source / "pages/test123").glob("*.jsonl")} == baseline
    with pytest.raises(GallicaError, match="must differ"):
        seed_checkpoints(source, source, ["test123"])


def test_interrupted_unbounded_three_document_run_resumes_without_duplicates(tmp_path):
    interrupted = True

    def handler(request):
        nonlocal interrupted
        if request.url.path.endswith("OAIRecord"):
            return httpx.Response(200, content=(FIXTURES / "metadata.xml").read_bytes())
        if request.url.path.endswith("Pagination"):
            return httpx.Response(200, content=(FIXTURES / "pagination.xml").read_bytes())
        if (
            request.url.params["O"] == "other456"
            and request.url.params["Deb"] == "2"
            and interrupted
        ):
            interrupted = False
            raise KeyboardInterrupt
        return httpx.Response(200, content=(FIXTURES / "alto.xml").read_bytes())

    documents = ["test123", "other456", "third789"]
    with GallicaClient(
        tmp_path / "cache", transport=httpx.MockTransport(handler), interval=0
    ) as client:
        first = ingest(client, documents, tmp_path / "full", tmp_path / "first.md")
        assert first["interrupted"]
        resumed = ingest(client, documents, tmp_path / "full", tmp_path / "resumed.md")
    assert resumed["resumed"] == 4
    assert resumed["retrieved"] == 5
    rows = [json.loads(line) for line in (tmp_path / "full/corpus.jsonl").read_text().splitlines()]
    assert len(rows) == len({(p["document_ark"], p["physical_page"]) for p in rows}) == 9
