"""Document/SRU API client. Never download whole-volume OCR or scrape viewer HTML."""

from __future__ import annotations

import hashlib
import json
import logging
import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any
from xml.etree.ElementTree import Element, ParseError

import httpx
from defusedxml.common import DefusedXmlException
from defusedxml.ElementTree import fromstring

from .models import Document
from .storage import atomic_write

BASE = "https://gallica.bnf.fr"
DC = "{http://purl.org/dc/elements/1.1/}"
SRU = "{http://www.loc.gov/zing/srw/}"
DEFAULT_QUERY = (
    '(dc.title all "Tunisie" or dc.subject all "Tunisie") '
    'and dc.date >= "1881" and dc.date <= "1939" and dc.type all "monographie"'
)


class GallicaError(Exception):
    """An HTTP, access, or invalid-response failure; never an empty OCR page."""


class UnavailableOCR(GallicaError):
    """The server explicitly reports absent OCR."""


def xml_root(data: bytes) -> Element:
    try:
        # Some live BnF ALTO responses contain UTF-8 bytes but declare ISO-8859-1.
        # Prefer valid UTF-8; retain declaration-based parsing for actual legacy bytes.
        try:
            decoded = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            return fromstring(data)
        return fromstring(decoded)
    except (ParseError, DefusedXmlException) as exc:
        raise GallicaError(f"Malformed or unsafe XML: {exc}") from exc


def local_name(node: Element) -> str:
    return node.tag.rsplit("}", 1)[-1]


def ark_id(value: str) -> str:
    match = re.fullmatch(r"(?:https?://gallica\.bnf\.fr/)?(?:ark:/12148/)?([a-z0-9]+)", value)
    if not match:
        raise GallicaError(f"Invalid document ARK: {value!r}")
    return match[1]


def parse_metadata(data: bytes, ark: str) -> Document:
    root = xml_root(data)
    values: dict[str, list[str]] = {}
    for node in root.iter():
        if node.tag.startswith(DC) and node.text:
            values.setdefault(local_name(node), []).append(node.text.strip())
    if not values.get("title"):
        raise GallicaError("Metadata response has no Dublin Core title")
    date = next(iter(values.get("date", [])), None)
    year = re.search(r"(?<!\d)(1[0-9]{3})(?!\d)", date or "")
    mode = next((n.text for n in root.iter() if local_name(n) == "mode_indexation"), None)
    return Document(
        ark=ark_id(ark),
        source_url=f"{BASE}/ark:/12148/{ark_id(ark)}",
        title=values["title"][0],
        authors=values.get("creator", []),
        publication_date=date,
        publication_year=int(year[1]) if year else None,
        publishers=values.get("publisher", []),
        institutions=values.get("source", []),
        languages=values.get("language", []),
        rights=values.get("rights", []),
        subjects=values.get("subject", []),
        types=values.get("type", []),
        indexed_text=mode.strip() == "text" if mode else None,
    )


def parse_pagination(data: bytes) -> list[int]:
    root = xml_root(data)
    try:
        orders = [int(n.text or "") for n in root.iter() if local_name(n) == "ordre"]
        count = next(
            (int(n.text or "") for n in root.iter() if local_name(n) == "nbVueImages"), None
        )
    except ValueError as exc:
        raise GallicaError("Noninteger pagination") from exc
    if not orders or orders != list(range(1, len(orders) + 1)):
        raise GallicaError("Missing, duplicate, or nonsequential physical page orders")
    if count is not None and count != len(orders):
        raise GallicaError("Pagination count disagrees with physical page orders")
    return orders


def parse_alto(data: bytes) -> str:
    root = xml_root(data)
    if local_name(root).lower() != "alto":
        raise UnavailableOCR("Response is not ALTO")
    if not any(local_name(n) == "Page" for n in root.iter()):
        raise GallicaError("ALTO has no Page element")
    # Preserve line boundaries and raw hyphen fragments for the audit, rather than repairing them.
    return "\n".join(
        " ".join(
            n.attrib["CONTENT"]
            for n in line.iter()
            if local_name(n) in {"String", "HYP"} and "CONTENT" in n.attrib
        )
        for line in root.iter()
        if local_name(line) == "TextLine"
    )


def parse_search(data: bytes) -> tuple[list[Document], int]:
    root = xml_root(data)
    if list(root.iter(f"{SRU}diagnostics")) or any(
        local_name(n) == "diagnostic" for n in root.iter()
    ):
        raise GallicaError("SRU diagnostic: " + " ".join(root.itertext())[:1000])
    total_node = root.find(f".//{SRU}numberOfRecords")
    if total_node is None:
        raise GallicaError("Not an SRU search response")
    try:
        total = int(total_node.text or "")
    except ValueError as exc:
        raise GallicaError("Invalid SRU result count") from exc
    documents = []
    for record in root.iter(f"{SRU}recordData"):
        ids = [n.text or "" for n in record.iter(f"{DC}identifier")]
        ark = next(
            (
                value
                for value in ids
                if re.fullmatch(r"https?://gallica\.bnf\.fr/ark:/12148/[a-z0-9]+", value)
            ),
            None,
        )
        if ark:
            from xml.etree.ElementTree import tostring

            documents.append(parse_metadata(tostring(record), ark))
    return documents, total


class GallicaClient:
    def __init__(
        self,
        cache: Path = Path(".cache/gallica"),
        *,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
        interval: float = 1.0,
        offline: bool = False,
        retries: int = 3,
    ) -> None:
        self.offline = offline
        self.cache = cache
        self.cache.mkdir(parents=True, exist_ok=True)
        self.http = httpx.Client(
            timeout=httpx.Timeout(30, connect=10),
            follow_redirects=True,
            headers={"User-Agent": "TunisianArchivesExplorer/0.1 (noncommercial source/OCR audit)"},
            transport=transport,
            trust_env=not offline,
        )
        self.sleep, self.interval, self.retries = sleep, interval, retries
        self.last_request: float | None = None
        self.last_text_request: float | None = None
        self.last_alto_request: float | None = None

    def __enter__(self) -> GallicaClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.http.close()

    def get(self, path: str, params: dict[str, str | int] | None = None) -> bytes:
        url = str(httpx.URL(BASE + path, params=params))
        key = hashlib.sha256(url.encode()).hexdigest()
        dest = self.cache / f"{key}.body"
        if dest.exists():
            try:
                body = dest.read_bytes()
                provenance = json.loads(dest.with_suffix(".json").read_text())
                if (
                    provenance["url"] == url
                    and provenance["sha256"] == hashlib.sha256(body).hexdigest()
                    and isinstance(provenance["retrieved_unix"], (int, float))
                ):
                    return body
            except (OSError, ValueError, KeyError, TypeError):
                pass  # An interrupted or corrupt cache entry is not a successful response.
        if self.offline:
            raise GallicaError(f"Not cached in offline mode: {url}")
        for attempt in range(self.retries + 1):
            if self.last_request is not None:
                self.sleep(max(0, self.interval - (time.monotonic() - self.last_request)))
            if path.endswith(".texteBrut") and self.interval > 0:
                if self.last_text_request is not None:
                    self.sleep(max(0, 13 - (time.monotonic() - self.last_text_request)))
                self.last_text_request = time.monotonic()
            if path == "/RequestDigitalElement" and self.interval > 0:
                if self.last_alto_request is not None:
                    self.sleep(max(0, 13 - (time.monotonic() - self.last_alto_request)))
                self.last_alto_request = time.monotonic()
            self.last_request = time.monotonic()
            try:
                response = self.http.get(url)
            except httpx.TransportError as exc:
                if attempt == self.retries:
                    raise GallicaError(f"Network failure for {url}: {exc}") from exc
                logging.getLogger(__name__).warning(
                    "Gallica transport retry %s for %s: %s", attempt + 1, url, type(exc).__name__
                )
                self.sleep(2**attempt)
                continue
            if response.status_code == 429 or response.status_code >= 500:
                if attempt < self.retries:
                    delay = response.headers.get("Retry-After", "")
                    # Do not silently retry sooner than an unusually long server instruction.
                    if delay.isdigit() and int(delay) > 60:
                        raise GallicaError(f"Retry later ({delay}s): {url}")
                    backoff = max(2**attempt, int(delay) if delay.isdigit() else 0)
                    logging.getLogger(__name__).warning(
                        "Gallica HTTP %s, retry after %ss: %s", response.status_code, backoff, url
                    )
                    self.sleep(backoff)
                    continue
            if response.status_code in {404, 410}:
                raise UnavailableOCR(f"HTTP {response.status_code}: {url}")
            if response.is_error:
                raise GallicaError(f"HTTP {response.status_code}: {url}")
            body = response.content
            if re.search(rb"<!doctype html|<html\b", body[:2048], re.I):
                raise GallicaError(f"HTML/challenge returned instead of API data: {url}")
            atomic_write(dest, body)
            atomic_write(
                dest.with_suffix(".json"),
                (
                    json.dumps(
                        {
                            "url": url,
                            "retrieved_unix": time.time(),
                            "content_type": response.headers.get("content-type"),
                            "sha256": hashlib.sha256(body).hexdigest(),
                        },
                        indent=2,
                    )
                    + "\n"
                ).encode("utf-8"),
            )
            return body
        raise GallicaError(f"Retries exhausted: {url}")

    def discover(self, query: str = DEFAULT_QUERY, limit: int = 15) -> list[Document]:
        if not 1 <= limit <= 100:
            raise GallicaError("Discovery limit must be between 1 and 100")
        documents: list[Document] = []
        start = 1
        while len(documents) < limit:
            batch, total = parse_search(
                self.get(
                    "/SRU",
                    {
                        "version": "1.2",
                        "operation": "searchRetrieve",
                        "query": query,
                        "startRecord": start,
                        "maximumRecords": min(10, limit - len(documents)),
                    },
                )
            )
            documents.extend(batch)
            start += min(10, limit - len(documents) + len(batch))
            if start > total or not batch:
                break
        return list({d.ark: d for d in documents}.values())[:limit]

    def metadata(self, ark: str) -> Document:
        return parse_metadata(self.get("/services/OAIRecord", {"ark": ark_id(ark)}), ark)

    def pagination(self, ark: str) -> list[int]:
        return parse_pagination(self.get("/services/Pagination", {"ark": ark_id(ark)}))

    def plain_text(self, ark: str, page: int) -> str:
        if page < 1:
            raise GallicaError("Page must be positive")
        data = self.get(f"/ark:/12148/{ark_id(ark)}/f{page}n1.texteBrut")
        # Never count server errors or markup as OCR. Empty text is a valid sampled blank.
        text = data.decode("utf-8-sig", errors="replace")
        if text.lstrip().startswith("<"):
            raise UnavailableOCR("Plain-text endpoint returned markup")
        return text

    def alto(self, ark: str, page: int) -> str:
        if page < 1:
            raise GallicaError("Page must be positive")
        return parse_alto(
            self.get(
                "/RequestDigitalElement",
                {
                    "O": ark_id(ark),
                    "E": "ALTO",
                    "Deb": page,
                },
            )
        )

    def provenance(self, path: str, params: dict[str, str | int] | None = None) -> dict[str, Any]:
        """Verify the cached body and sidecar, retaining the original retrieval time."""
        url = str(httpx.URL(BASE + path, params=params))
        key = hashlib.sha256(url.encode()).hexdigest()
        dest = self.cache / f"{key}.body"
        try:
            info: dict[str, Any] = json.loads(dest.with_suffix(".json").read_text())
            if (
                info["url"] != url
                or info["sha256"] != hashlib.sha256(dest.read_bytes()).hexdigest()
            ):
                raise ValueError("hash or URL mismatch")
            if not isinstance(info["retrieved_unix"], (float, int)):
                raise ValueError("missing retrieval timestamp")
            return info
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise GallicaError(f"Invalid cached provenance for {url}: {exc}") from exc

    def pagination_labels(self, ark: str) -> dict[int, str | None]:
        data = self.get("/services/Pagination", {"ark": ark_id(ark)})
        parse_pagination(data)
        labels: dict[int, str | None] = {}
        for node in xml_root(data).iter():
            if local_name(node) != "page":
                continue
            fields = {local_name(child): (child.text or "").strip() for child in node}
            label = fields.get("numero")
            labels[int(fields["ordre"])] = label if label and label.upper() != "NP" else None
        return labels
