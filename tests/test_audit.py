import json
from pathlib import Path

import httpx

from tunisian_archives.cli import audit, write_report
from tunisian_archives.gallica import GallicaClient
from tunisian_archives.ocr_audit import indicators, sample_pages

FIXTURES = Path(__file__).parent / "fixtures"


def test_sampling():
    assert sample_pages(list(range(1, 101))) == [11, 51, 90]
    assert sample_pages([1]) == [1]
    assert sample_pages([]) == []


def test_indicators():
    result = indicators(["Bonjour le monde.", "", "x z \ufffd\x00"])
    assert result["total_characters"] == 23
    assert result["total_words"] == 5
    assert result["empty_page_ratio"] == 1 / 3
    assert result["invalid_character_ratio"] == 2 / 23
    assert result["fragmented_word_ratio"] == 2 / 5
    assert indicators([])["empty_page_ratio"] is None
    assert indicators([""])["empty_page_ratio"] == 1


def test_audit_success_and_report(tmp_path):
    def handler(request):
        if request.url.path.endswith("OAIRecord"):
            body = (FIXTURES / "metadata.xml").read_bytes()
        elif request.url.path.endswith("Pagination"):
            body = (FIXTURES / "pagination.xml").read_bytes()
        elif request.url.path.endswith("RequestDigitalElement"):
            body = (FIXTURES / "alto.xml").read_bytes()
        else:
            body = b"La Tunisie\nhistoire -"
        return httpx.Response(200, content=body)

    with GallicaClient(
        tmp_path / "cache", transport=httpx.MockTransport(handler), interval=0, sleep=lambda _: None
    ) as client:
        result = audit(
            client,
            {"ark": "test123", "decision": "recommend", "reason": "Synthetic editorial test"},
            tmp_path / "samples",
        )
    assert result["status"] == "ocr_retrieved"
    assert result["recommendation_valid"]
    assert len(result["pages"]) == 3
    assert result["indicators"]["retrieved_pages"] == 3
    assert len(list((tmp_path / "samples").rglob("*.txt"))) == 6
    write_report([result], tmp_path / "report.md")
    assert "La Tunisie" in (tmp_path / "report.md").read_text()
    json.dumps(result)


def test_failed_pages_are_not_empty(tmp_path):
    def handler(request):
        if request.url.path.endswith("OAIRecord"):
            return httpx.Response(200, content=(FIXTURES / "metadata.xml").read_bytes())
        if request.url.path.endswith("Pagination"):
            return httpx.Response(200, content=(FIXTURES / "pagination.xml").read_bytes())
        return httpx.Response(404)

    with GallicaClient(
        tmp_path / "cache", transport=httpx.MockTransport(handler), interval=0, sleep=lambda _: None
    ) as client:
        result = audit(client, {"ark": "test123"}, tmp_path / "samples")
    assert result["status"] == "partial_or_unavailable"
    assert result["indicators"]["empty_page_ratio"] is None
    assert result["indicators"]["sampled_pages"] == 3
    assert not result["recommendation_valid"]


def test_line_end_fragments_with_alto_hyphen_elements():
    assert indicators(["com- -\npagnons"])["fragmented_word_ratio"] == 0.5


def test_alto_only_does_not_call_plain_text(tmp_path):
    def handler(request):
        assert not request.url.path.endswith(".texteBrut")
        name = (
            "metadata.xml"
            if request.url.path.endswith("OAIRecord")
            else ("pagination.xml" if request.url.path.endswith("Pagination") else "alto.xml")
        )
        return httpx.Response(200, content=(FIXTURES / name).read_bytes())

    with GallicaClient(
        tmp_path / "cache", transport=httpx.MockTransport(handler), interval=0
    ) as client:
        result = audit(client, {"ark": "test123"}, tmp_path / "samples", alto_only=True)
    assert result["status"] == "ocr_retrieved"
    assert all(not page["errors"] for page in result["pages"])


def test_one_blank_page_invalidates_complete_recommendation(tmp_path):
    def handler(request):
        if request.url.path.endswith("OAIRecord"):
            body = (FIXTURES / "metadata.xml").read_bytes()
        elif request.url.path.endswith("Pagination"):
            body = (FIXTURES / "pagination.xml").read_bytes()
        elif request.url.params["Deb"] == "2":
            body = b"<alto><Layout><Page/></Layout></alto>"
        else:
            body = (FIXTURES / "alto.xml").read_bytes()
        return httpx.Response(200, content=body)

    with GallicaClient(
        tmp_path / "cache", transport=httpx.MockTransport(handler), interval=0
    ) as client:
        result = audit(
            client,
            {"ark": "test123", "decision": "recommend", "reason": "Regression test"},
            tmp_path / "samples",
            alto_only=True,
        )
    assert result["status"] == "partial_or_unavailable"
    assert result["indicators"]["retrieved_pages"] == 3
    assert result["indicators"]["empty_page_ratio"] == 1 / 3
    assert result["recommendation_valid"] is False
