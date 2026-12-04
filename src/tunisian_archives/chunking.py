"Deterministic, page-contained chunks derived only from a locked retrieval export."

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import yaml

from .corpus import Page, encoded
from .storage import atomic_write

CHUNKING_VERSION = "2a.chunks1"
DEFAULT_MANIFEST = Path("data/corpus_manifest.yaml")
DEFAULT_OUTPUT = Path("data/processed/phase2a")
POLICY = {
    "version": CHUNKING_VERSION,
    "target_words": 300,
    "minimum_words": 250,
    "maximum_words": 350,
    "overlap_words": 30,
    "offset_unit": "Python Unicode character indices, half-open, in exact index_text",
    "warning_mapping": (
        "All literal result occurrences overlapping a chunk; page fallback"
        " if none. Conservative, may overattribute repeated fragments."
    ),
}
FIELDS = [
    "document_ark",
    "title",
    "authors",
    "publication_year",
    "physical_page",
    "printed_page_label",
    "source_url",
    "archival_cleaning_version",
    "index_normalization_version",
]


def sha256(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def load_retrieval(
    manifest_path: Path = DEFAULT_MANIFEST,
) -> tuple[dict[str, Any], list[Page], Path]:
    body = manifest_path.read_bytes()
    manifest = yaml.safe_load(body)
    if manifest.get("status") != "locked":
        raise ValueError("A locked corpus manifest is required")
    candidates = [
        name
        for name, info in manifest["outputs"].items()
        if info["sha256"] == manifest["retrieval_view_sha256"]
    ]
    if len(candidates) != 1:
        raise ValueError("Manifest must identify exactly one combined retrieval export by hash")
    relative = Path(candidates[0])
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError("Unsafe manifest export path")
    source = Path(manifest["bundle"]) / relative
    payload = source.read_bytes()
    if sha256(payload) != manifest["retrieval_view_sha256"]:
        raise ValueError("Locked retrieval export hash mismatch")
    pages = [json.loads(line) for line in payload.decode().splitlines()]
    expected = {(d["gallica_ark"], n) for d in manifest["documents"] for n in d["included_pages"]}
    actual = [(p["document_ark"], p["physical_page"]) for p in pages]
    if (
        len(pages) != manifest["total_indexable_prose_pages"]
        or len(set(actual)) != len(actual)
        or set(actual) != expected
    ):
        raise ValueError("Retrieval page sequence/manifest inclusions mismatch")
    for p in pages:
        if (
            p.get("indexable") is not True
            or p.get("category") != "body_prose"
            or not p["index_text"].strip()
        ):
            raise ValueError("Only nonempty indexable prose pages may be chunked")
        if (
            p["archival_cleaning_version"] != manifest["archival_cleaning_version"]
            or p["index_normalization_version"] != manifest["index_normalization_version"]
        ):
            raise ValueError("Page pipeline provenance mismatch")
    return manifest, pages, source


def _warnings(page: Page, start: int, end: int) -> list[Page]:
    warnings = []
    text = page["index_text"]
    for d in page.get("normalization_decisions", []):
        if d["category"] == "join":
            continue
        spans = [(m.start(), m.end()) for m in re.finditer(re.escape(d["result"]), text)]
        affected = [(a, b) for a, b in spans if a < end and b > start]
        if affected or not spans:
            warnings.append(
                {
                    **d,
                    "reviewed": True,
                    "index_char_spans": affected,
                    "mapping_scope": "literal_overlap" if spans else "page_fallback",
                }
            )
    return warnings


def chunk_page(page: Page, manifest_hash: str) -> list[Page]:
    text = page["index_text"]
    words = list(re.finditer(r"\S+", text))
    if not words:
        raise ValueError("An indexable page cannot silently disappear")
    chunks = []
    start_word = 0
    while start_word < len(words):
        if len(words) - start_word <= 350:
            end_word = len(words)
        else:
            paragraph, sentence = [], []
            for i in range(start_word + 250, min(start_word + 350, len(words)) + 1):
                gap = text[words[i - 1].end() : words[i].start()] if i < len(words) else ""
                previous = words[i - 1][0].rstrip("»\"')")
                if "\n\n" in gap:
                    paragraph.append(i)
                elif previous.endswith((".", "!", "?", ";")) and previous.casefold() not in {
                    "m.",
                    "mme.",
                    "mm.",
                    "dr.",
                    "etc.",
                }:
                    sentence.append(i)
            choices = paragraph or sentence or [start_word + 300]
            end_word = min(choices, key=lambda i: (abs(i - start_word - 300), i))
        start = 0 if start_word == 0 else words[start_word].start()
        end = len(text) if end_word == len(words) else words[end_word].start()
        exact = text[start:end]
        text_hash = sha256(exact.encode())
        identity = {
            "ark": page["document_ark"],
            "page": page["physical_page"],
            "start": start,
            "end": end,
            "chunking_version": CHUNKING_VERSION,
            "text_sha256": text_hash,
        }
        warnings = _warnings(page, start, end)
        flags = [
            f
            for f in page.get("quality_flags", [])
            if f not in {"retained_hyphenation", "unresolved_hyphenation"}
        ]
        if warnings:
            flags.append("reviewed_retained_hyphenation")
        if any(d["unresolved"] for d in warnings):
            flags.append("reviewed_unresolved_hyphenation")
        chunks.append(
            {
                **{k: page[k] for k in FIELDS},
                "chunk_id": (
                    f"{page['document_ark']}-f{page['physical_page']:04d}-"
                    f"{sha256(encoded(identity))[:24]}"
                ),
                "chunking_version": CHUNKING_VERSION,
                "manifest_sha256": manifest_hash,
                "char_start": start,
                "char_end": end,
                "word_start": start_word,
                "word_end": end_word,
                "word_count": end_word - start_word,
                "text": exact,
                "text_sha256": text_hash,
                "page_quality_flags": page.get("quality_flags", []),
                "warning_flags": sorted(set(flags)),
                "normalization_warnings": warnings,
            }
        )
        if end_word == len(words):
            break
        start_word = end_word - 30
    return chunks


def build_chunks(
    manifest_path: Path = DEFAULT_MANIFEST, output: Path = DEFAULT_OUTPUT
) -> dict[str, Any]:
    manifest, pages, source = load_retrieval(manifest_path)
    manifest_hash = sha256(manifest_path.read_bytes())
    chunks = [
        c
        for p in sorted(pages, key=lambda p: (p["document_ark"], p["physical_page"]))
        for c in chunk_page(p, manifest_hash)
    ]
    payload = b"".join(encoded(c) + b"\n" for c in chunks)
    metadata = {
        "chunking_policy": POLICY,
        "manifest_sha256": manifest_hash,
        "source_export": str(source),
        "source_export_sha256": manifest["retrieval_view_sha256"],
        "chunk_count": len(chunks),
        "page_count": len(pages),
        "document_count": len(manifest["documents"]),
        "chunks_per_document": dict(sorted(Counter(c["document_ark"] for c in chunks).items())),
        "chunks_sha256": sha256(payload),
        "total_words_including_overlap": sum(c["word_count"] for c in chunks),
        "chunks_with_reviewed_uncertainty": sum(
            any(d["unresolved"] for d in c["normalization_warnings"]) for c in chunks
        ),
    }
    # Metadata is the commit marker: consumers verify its hash against the complete JSONL.
    atomic_write(output / "chunks.jsonl", payload)
    atomic_write(output / "chunks.metadata.json", encoded(metadata) + b"\n")
    return metadata


def load_chunks(
    output: Path = DEFAULT_OUTPUT, manifest_path: Path = DEFAULT_MANIFEST
) -> tuple[list[Page], dict[str, Any]]:
    metadata = json.loads((output / "chunks.metadata.json").read_text())
    payload = (output / "chunks.jsonl").read_bytes()
    if metadata["manifest_sha256"] != sha256(manifest_path.read_bytes()) or metadata[
        "chunks_sha256"
    ] != sha256(payload):
        raise ValueError("Chunk/manifest hash mismatch; rebuild the derived artifacts")
    if metadata["chunking_policy"] != POLICY:
        raise ValueError("Unsupported chunking policy")
    manifest, pages, _ = load_retrieval(manifest_path)
    chunks = [json.loads(line) for line in payload.decode().splitlines()]
    by_page = {(p["document_ark"], p["physical_page"]): p for p in pages}
    represented = {(c["document_ark"], c["physical_page"]) for c in chunks}
    if (
        represented != set(by_page)
        or len({c["chunk_id"] for c in chunks}) != len(chunks)
        or len(chunks) != metadata["chunk_count"]
    ):
        raise ValueError("Incomplete chunk page coverage or duplicate identities")
    for c in chunks:
        p = by_page[(c["document_ark"], c["physical_page"])]
        if (
            any(c[k] != p[k] for k in FIELDS)
            or c["text"] != p["index_text"][c["char_start"] : c["char_end"]]
            or sha256(c["text"].encode()) != c["text_sha256"]
            or c["manifest_sha256"] != metadata["manifest_sha256"]
        ):
            raise ValueError("Chunk citation/text provenance mismatch")
    expected_payload = b"".join(
        encoded(c) + b"\n"
        for p in sorted(pages, key=lambda p: (p["document_ark"], p["physical_page"]))
        for c in chunk_page(p, metadata["manifest_sha256"])
    )
    if (
        payload != expected_payload
        or metadata["source_export_sha256"] != manifest["retrieval_view_sha256"]
        or metadata["page_count"] != len(pages)
    ):
        raise ValueError(
            "Chunk identities, warnings or source metadata differ from deterministic derivation"
        )
    return chunks, {
        **metadata,
        "corpus_summary": [
            {
                "ark": d["gallica_ark"],
                "title": d["catalogue_metadata"]["title"],
                "year": d["catalogue_metadata"]["publication_year"],
                "physical_pages": d["total_physical_pages"],
                "indexable_pages": d["included_count"],
            }
            for d in manifest["documents"]
        ],
    }
