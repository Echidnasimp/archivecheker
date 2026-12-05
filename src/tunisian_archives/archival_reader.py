"""Read-only canonical archival pages, scan provenance and page-level search presentation."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import yaml
from markupsafe import Markup, escape

from .bm25 import BM25, tokens
from .corpus import Page
from .text_cleaning import quality_flags


def highlight(text: str, query: str) -> Markup:
    terms = set(tokens(query))
    parts = []
    end = 0
    for match in re.finditer(r"[^\W_]+", text, re.UNICODE):
        if set(tokens(match[0])) & terms:
            parts.append(escape(text[end : match.start()]))
            parts.append(Markup("<mark>") + escape(match[0]) + Markup("</mark>"))
            end = match.end()
    parts.append(escape(text[end:]))
    return Markup("").join(parts)


def contextual_excerpt(text: str, query: str, width: int = 260) -> str:
    terms = set(tokens(query))
    position = next(
        (m.start() for m in re.finditer(r"[^\W_]+", text) if set(tokens(m[0])) & terms), 0
    )
    start = max(0, position - 65)
    if start:
        boundary = text.find(" ", start, position)
        start = boundary + 1 if boundary >= 0 else start
    end = min(len(text), start + width)
    if end < len(text):
        boundary = text.rfind(" ", start, end)
        end = boundary if boundary > start else end
    return ("…" if start else "") + text[start:end] + ("…" if end < len(text) else "")


def page_search(
    engine: BM25, query: str, *, ark: str = "", page: int = 1, limit: int = 10
) -> dict[str, Any]:
    if page < 1 or limit < 1:
        raise ValueError("Positive result page and size required")
    grouped: dict[tuple[str, int], Page] = {}
    for hit in engine.search(query, len(engine.chunks)) if query.strip() else []:
        if ark and hit["document_ark"] != ark:
            continue
        key = hit["document_ark"], hit["physical_page"]
        if key not in grouped:
            grouped[key] = {**hit, "matching_chunk_ids": [], "matching_chunk_count": 0}
        elif (-hit["score"], hit["chunk_id"]) < (-grouped[key]["score"], grouped[key]["chunk_id"]):
            previous = grouped[key]
            grouped[key] = {
                **hit,
                "matching_chunk_ids": previous["matching_chunk_ids"],
                "matching_chunk_count": previous["matching_chunk_count"],
            }
        grouped[key]["matching_chunk_ids"].append(hit["chunk_id"])
        grouped[key]["matching_chunk_count"] += 1
    ordered = sorted(
        grouped.values(), key=lambda h: (-h["score"], h["document_ark"], h["physical_page"])
    )
    offset = (page - 1) * limit
    selected = []
    for rank, hit in enumerate(ordered[offset : offset + limit], offset + 1):
        excerpt = contextual_excerpt(hit["text"], query)
        selected.append(
            {
                **hit,
                "rank": rank,
                "excerpt": excerpt,
                "highlighted_excerpt": highlight(excerpt, query),
            }
        )
    return {
        "results": selected,
        "total": len(ordered),
        "page": page,
        "limit": limit,
        "previous": page - 1 if page > 1 else None,
        "next": page + 1 if offset + limit < len(ordered) else None,
    }


def search_url(query: str, limit: int = 10, page: int = 1, ark: str = "") -> str:
    return "/?" + urlencode({"q": query, "limit": limit, "page": page, "ark": ark})


class Archive:
    def __init__(self, manifest_path: Path) -> None:
        manifest = yaml.safe_load(manifest_path.read_text())
        self.manifest = manifest
        self.manifest_sha256 = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
        self.bundle = Path(manifest["bundle"])
        self.documents: dict[str, Page] = {}
        self.pages: dict[tuple[str, int], Page] = {}
        self.scans: dict[tuple[str, int], Page] = {}
        if manifest.get("status") != "locked":
            raise ValueError("Archival reader requires a locked manifest")
        raw = self._export(manifest["archival_corpus_sha256"])
        indexed = {
            (p["document_ark"], p["physical_page"]): p
            for p in self._export(manifest["retrieval_view_sha256"])
        }
        expected: set[tuple[str, int]] = set()
        for document in manifest["documents"]:
            ark = document["gallica_ark"]
            catalogue = document["catalogue_metadata"]
            self.documents[ark] = {
                **document,
                "ark": ark,
                "title": catalogue["title"],
                "authors": catalogue["authors"],
                "publication_year": catalogue["publication_year"],
            }
            expected.update((ark, n) for n in range(1, document["total_physical_pages"] + 1))
            # Scan files are optional for the reader: unavailable/corrupt local previews fall back.
            for path, digest in document.get("input_sha256", {}).items():
                if "scan_provenance" not in Path(path).name:
                    continue
                candidate = Path(path)
                if (
                    candidate.is_file()
                    and hashlib.sha256(candidate.read_bytes()).hexdigest() == digest
                ):
                    scans = json.loads(candidate.read_text())
                    if scans.get("ark") == ark:
                        self.scans.update({(ark, int(n)): p for n, p in scans["pages"].items()})
        exclusions = {
            (d["gallica_ark"], p["physical_page"]): p
            for d in manifest["documents"]
            for p in d["excluded_pages"]
        }
        for p in raw:
            key = p["document_ark"], p["physical_page"]
            if key in self.pages:
                raise ValueError("Duplicate canonical archival page")
            index = indexed.get(key)
            self.pages[key] = {
                **p,
                "indexable": index is not None,
                "index_text": index["index_text"] if index else None,
                "raw_text": p["raw_text"],
                "raw_ocr_flags": quality_flags(p["raw_text"]),
                "warning_flags": index["quality_flags"] if index else [],
                "normalization_warnings": [
                    d for d in index["normalization_decisions"] if d["category"] != "join"
                ]
                if index
                else [],
                "exclusion_reason": exclusions.get(key, {}).get("reason"),
                "subtype": exclusions.get(key, {}).get("subtype"),
            }
        if set(self.pages) != expected or len(raw) != manifest["total_physical_pages"]:
            raise ValueError("Canonical archive is incomplete")
        if set(indexed) != {
            (d["gallica_ark"], n) for d in manifest["documents"] for n in d["included_pages"]
        }:
            raise ValueError("Canonical index inclusion mismatch")

    def _export(self, digest: str) -> list[Page]:
        names = [
            name for name, info in self.manifest["outputs"].items() if info["sha256"] == digest
        ]
        if len(names) != 1:
            raise ValueError("Manifest must uniquely identify canonical export")
        relative = Path(names[0])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Unsafe canonical export path")
        data = (self.bundle / relative).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Canonical export hash mismatch")
        return [json.loads(line) for line in data.decode().splitlines()]

    def document(self, ark: str) -> Page:
        return self.documents[ark]

    def page(self, ark: str, number: int) -> Page:
        return self.pages[ark, number]

    def page_numbers(self, ark: str) -> list[int]:
        self.document(ark)
        return sorted(number for doc, number in self.pages if doc == ark)

    def navigation(self, ark: str, number: int) -> tuple[int | None, int | None]:
        numbers = self.page_numbers(ark)
        position = numbers.index(number)
        return (
            numbers[position - 1] if position else None,
            numbers[position + 1] if position + 1 < len(numbers) else None,
        )

    def local_scan(self, ark: str, number: int) -> Path | None:
        self.page(ark, number)
        scan = self.scans.get((ark, number), {})
        path = Path(scan.get("cache_body", ""))
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == scan.get("sha256"):
            return path
        return None

    def scan_fallback(self, ark: str, number: int) -> str:
        self.page(ark, number)
        return f"https://gallica.bnf.fr/iiif/ark:/12148/{ark}/f{number}/full/256,/0/native.jpg"
