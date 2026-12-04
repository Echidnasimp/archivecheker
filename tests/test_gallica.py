from pathlib import Path

import httpx
import pytest

from tunisian_archives.gallica import (
    GallicaClient,
    GallicaError,
    UnavailableOCR,
    ark_id,
    parse_alto,
    parse_metadata,
    parse_pagination,
    parse_search,
)

FIXTURES = Path(__file__).parent / "fixtures"


def test_metadata():
    doc = parse_metadata((FIXTURES / "metadata.xml").read_bytes(), "test123")
    assert doc.title == "Synthetic test title"
    assert doc.authors == ["Test author"]
    assert doc.publication_year == 1905
    assert doc.institutions == ["Test institution"]
    assert doc.languages == ["fre"]
    assert doc.indexed_text is True
    assert doc.page_count is None
    assert "TEST ONLY" in doc.rights[0]


def test_unknown_metadata():
    doc = parse_metadata(
        b'<x xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Test</dc:title></x>', "test123"
    )
    assert doc.rights == []
    assert doc.publication_year is None
    assert doc.indexed_text is None


def test_alto_and_physical_pagination():
    assert parse_alto((FIXTURES / "alto.xml").read_bytes()) == "La Tunisie\nhistoire -"
    assert parse_pagination((FIXTURES / "pagination.xml").read_bytes()) == [1, 2, 3]


@pytest.mark.parametrize(
    "xml",
    [
        b"<broken",
        b"<html/>",
        b"<error/>",
        b"<alto/>",
        b'<!DOCTYPE x [<!ENTITY x "bad">]><alto>&x;</alto>',
    ],
)
def test_bad_alto(xml):
    with pytest.raises(GallicaError):
        parse_alto(xml)


def test_blank_alto():
    assert parse_alto(b"<alto><Layout><Page/></Layout></alto>") == ""


@pytest.mark.parametrize(
    "xml",
    [
        b"<x/>",
        b"<x><ordre>no</ordre></x>",
        b"<x><ordre>2</ordre></x>",
        b"<x><ordre>1</ordre><nbVueImages>9</nbVueImages></x>",
    ],
)
def test_bad_pagination(xml):
    with pytest.raises(GallicaError):
        parse_pagination(xml)


def test_search_diagnostic():
    with pytest.raises(GallicaError, match="diagnostic"):
        parse_search(b"<x><diagnostic>unsupported query</diagnostic></x>")


def test_ark_validation():
    assert ark_id("https://gallica.bnf.fr/ark:/12148/test123") == "test123"
    with pytest.raises(GallicaError):
        ark_id("../../secrets")


def test_retry_cache_and_user_agent(tmp_path):
    calls = []
    sleeps = []

    def handler(request):
        calls.append(request)
        assert "TunisianArchivesExplorer" in request.headers["user-agent"]
        if len(calls) == 1:
            return httpx.Response(503)
        return httpx.Response(200, content=(FIXTURES / "metadata.xml").read_bytes())

    with GallicaClient(
        tmp_path, transport=httpx.MockTransport(handler), sleep=sleeps.append, interval=0
    ) as client:
        assert client.metadata("test123") == client.metadata("test123")
    assert len(calls) == 2
    assert 1 in sleeps
    assert len(list(tmp_path.glob("*.json"))) == 1


@pytest.mark.parametrize(
    "status,body,error",
    [
        (404, b"", UnavailableOCR),
        (403, b"blocked", GallicaError),
        (200, b"<html>challenge</html>", GallicaError),
        (200, b"<error>no text</error>", UnavailableOCR),
    ],
)
def test_ocr_failures_not_cached(tmp_path, status, body, error):
    transport = httpx.MockTransport(lambda _: httpx.Response(status, content=body))
    with GallicaClient(tmp_path, transport=transport, interval=0) as client:
        with pytest.raises(error):
            client.plain_text("test123", 1)
    if status != 200 or b"<html" in body:
        assert not list(tmp_path.glob("*.body"))


def test_network_retry_exhausted(tmp_path):
    calls = []

    def handler(request):
        calls.append(request)
        raise httpx.ReadTimeout("test timeout")

    with GallicaClient(
        tmp_path,
        transport=httpx.MockTransport(handler),
        sleep=lambda _: None,
        interval=0,
        retries=2,
    ) as client:
        with pytest.raises(GallicaError, match="Network failure"):
            client.metadata("test123")
    assert len(calls) == 3


def test_bounded_text_url(tmp_path):
    def handler(request):
        assert request.url.path.endswith("/f12n1.texteBrut")
        return httpx.Response(200, content="Texte é".encode())

    with GallicaClient(tmp_path, transport=httpx.MockTransport(handler)) as client:
        assert client.plain_text("test123", 12) == "Texte é"


def test_discover_pagination_and_bounds(tmp_path):
    calls = []

    def handler(request):
        start = int(request.url.params["startRecord"])
        maximum = int(request.url.params["maximumRecords"])
        calls.append((start, maximum))
        records = "".join(
            "<srw:record><srw:recordData><dc:dc>"
            f"<dc:title>Synthetic {i}</dc:title>"
            f"<dc:identifier>https://gallica.bnf.fr/ark:/12148/test{i}</dc:identifier>"
            "</dc:dc></srw:recordData></srw:record>"
            for i in range(start, start + maximum)
        )
        xml = (
            '<srw:searchRetrieveResponse xmlns:srw="http://www.loc.gov/zing/srw/" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/">'
            f"<srw:numberOfRecords>40</srw:numberOfRecords>{records}"
            "</srw:searchRetrieveResponse>"
        )
        return httpx.Response(200, content=xml.encode())

    with GallicaClient(tmp_path, transport=httpx.MockTransport(handler), interval=0) as client:
        docs = client.discover(limit=15)
    assert len(docs) == 15
    assert calls == [(1, 10), (11, 5)]
    assert docs[-1].ark == "test15"


def test_rate_limit_retry_after(tmp_path):
    calls = []
    delays = []

    def handler(request):
        calls.append(request)
        if len(calls) == 1:
            return httpx.Response(429, headers={"Retry-After": "4"})
        return httpx.Response(200, content=(FIXTURES / "metadata.xml").read_bytes())

    with GallicaClient(
        tmp_path, transport=httpx.MockTransport(handler), interval=0, sleep=delays.append
    ) as client:
        assert client.metadata("test123").title
    assert delays == [4, 0]


def test_malformed_metadata():
    with pytest.raises(GallicaError):
        parse_metadata(b"<broken", "test123")


def test_alto_misdeclared_utf8_and_real_latin1():
    xml = (
        '<?xml version="1.0" encoding="ISO-8859-1"?><alto><Page><TextLine>'
        '<String CONTENT="été concédées"/></TextLine></Page></alto>'
    )
    assert parse_alto(xml.encode("utf-8")) == "été concédées"
    assert parse_alto(xml.encode("iso-8859-1")) == "été concédées"


def test_offline_cache_never_connects(tmp_path):
    def handler(request):
        raise AssertionError("Offline client must not make HTTP requests")

    with GallicaClient(tmp_path, transport=httpx.MockTransport(handler), offline=True) as client:
        with pytest.raises(GallicaError, match="Not cached"):
            client.metadata("test123")


def test_interrupted_cache_pair_is_refetched(tmp_path):
    import hashlib

    import httpx

    from tunisian_archives.gallica import BASE

    url = str(httpx.URL(BASE + "/services/OAIRecord", params={"ark": "test123"}))
    body_path = tmp_path / (hashlib.sha256(url.encode()).hexdigest() + ".body")
    body_path.write_bytes(b"partial body without sidecar")
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(200, content=(FIXTURES / "metadata.xml").read_bytes())

    with GallicaClient(tmp_path, transport=httpx.MockTransport(handler), interval=0) as client:
        assert client.metadata("test123").title == "Synthetic test title"
        assert client.provenance("/services/OAIRecord", {"ark": "test123"})["sha256"]
    assert len(calls) == 1
    assert body_path.read_bytes() == (FIXTURES / "metadata.xml").read_bytes()


def test_cache_hash_mismatch_cannot_supply_offline_ocr(tmp_path):
    transport = httpx.MockTransport(lambda _: httpx.Response(200, content=b"Test OCR"))
    with GallicaClient(tmp_path, transport=transport) as client:
        assert client.plain_text("test123", 1) == "Test OCR"
    next(tmp_path.glob("*.body")).write_bytes(b"corrupted OCR")
    with GallicaClient(tmp_path, offline=True) as client:
        with pytest.raises(GallicaError):
            client.plain_text("test123", 1)


def test_cached_offline_access_ignores_unsupported_socks_proxy(tmp_path, monkeypatch):
    calls = []

    def handler(request):
        calls.append(request)
        return httpx.Response(200, content=(FIXTURES / "metadata.xml").read_bytes())

    with GallicaClient(tmp_path, transport=httpx.MockTransport(handler)) as client:
        assert client.metadata("test123").title == "Synthetic test title"
    monkeypatch.setenv("ALL_PROXY", "socks5h://127.0.0.1:9")
    monkeypatch.setenv("HTTP_PROXY", "socks5h://127.0.0.1:9")
    monkeypatch.setenv("HTTPS_PROXY", "socks5h://127.0.0.1:9")
    # No transport override: constructing an environment-aware client would import socksio.
    with GallicaClient(tmp_path, offline=True) as client:
        assert client.metadata("test123").title == "Synthetic test title"
        with pytest.raises(GallicaError, match="Not cached"):
            client.metadata("missing456")
    assert len(calls) == 1


def test_alto_requests_are_spaced_and_cache_hits_do_not_sleep(tmp_path, monkeypatch):
    clock = [0.0]
    requests = []

    def sleep(seconds):
        clock[0] += seconds

    def handler(request):
        requests.append(clock[0])
        return httpx.Response(200, content=(FIXTURES / "alto.xml").read_bytes())

    monkeypatch.setattr("tunisian_archives.gallica.time.monotonic", lambda: clock[0])
    with GallicaClient(tmp_path, transport=httpx.MockTransport(handler), sleep=sleep) as client:
        client.alto("test123", 1)
        client.alto("test123", 2)
        before = clock[0]
        client.alto("test123", 1)
        assert clock[0] == before
    assert requests == [0.0, 13.0]
