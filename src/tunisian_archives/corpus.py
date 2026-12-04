"""Sequential, resumable ALTO ingestion with independently verifiable page checkpoints."""

from __future__ import annotations

import fcntl
import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from .gallica import BASE, GallicaClient, GallicaError, ark_id, parse_alto
from .models import Document
from .storage import atomic_chunks, atomic_write
from .text_cleaning import (
    CLEANING_VERSION,
    WORD,
    boundary_candidates,
    clean_text,
    frequent_boundaries,
    quality_flags,
)

Page = dict[str, Any]


def encoded(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode(
        "utf-8"
    )


def seal(page: Page) -> Page:
    page = {k: v for k, v in page.items() if k != "record_sha256"}
    page["record_sha256"] = hashlib.sha256(encoded(page)).hexdigest()
    return page


def alto_params(ark: str, page: int) -> dict[str, str | int]:
    return {"O": ark, "E": "ALTO", "Deb": page}


def page_record(
    document: Document,
    page: int,
    label: str | None,
    raw: str,
    alto_provenance: dict[str, Any],
    metadata_hash: str,
    pagination_hash: str,
) -> Page:
    cleaned, operations = clean_text(raw)
    headers, footers = boundary_candidates(raw)
    return seal(
        {
            "schema_version": 1,
            "cleaning_version": CLEANING_VERSION,
            "document_ark": document.ark,
            "source_url": f"{document.source_url}/f{page}",
            "document_url": document.source_url,
            "title": document.title,
            "authors": document.authors,
            "publication_year": document.publication_year,
            "publishers": document.publishers,
            "institutions": document.institutions,
            "languages": document.languages,
            "rights": document.rights,
            "physical_page": page,
            "printed_page_label": label,
            "raw_text": raw,
            "cleaned_text": cleaned,
            "retrieved_at": datetime.fromtimestamp(
                alto_provenance["retrieved_unix"], UTC
            ).isoformat(),
            "alto_url": alto_provenance["url"],
            "alto_sha256": alto_provenance["sha256"],
            "metadata_sha256": metadata_hash,
            "pagination_sha256": pagination_hash,
            "cleaning_operations": operations,
            "quality_flags": quality_flags(raw),
            "candidate_headers": headers,
            "candidate_footers": footers,
        }
    )


def valid_checkpoint(client: GallicaClient, record: Page) -> bool:
    """Check content, pipeline, original cached bytes, source identity and retrieval time."""
    try:
        if record["record_sha256"] != seal(record)["record_sha256"]:
            return False
        ark, number = ark_id(record["document_ark"]), record["physical_page"]
        if not isinstance(number, int) or number < 1:
            return False
        if record["cleaning_version"] != CLEANING_VERSION or record["schema_version"] != 1:
            return False
        if record["source_url"] != f"{BASE}/ark:/12148/{ark}/f{number}":
            return False
        for endpoint, field in [
            ("OAIRecord", "metadata_sha256"),
            ("Pagination", "pagination_sha256"),
        ]:
            if client.provenance(f"/services/{endpoint}", {"ark": ark})["sha256"] != record[field]:
                return False
        info = client.provenance("/RequestDigitalElement", alto_params(ark, number))
        if record["alto_url"] != info["url"] or record["alto_sha256"] != info["sha256"]:
            return False
        timestamp = datetime.fromtimestamp(info["retrieved_unix"], UTC).isoformat()
        if record["retrieved_at"] != timestamp:
            return False
        # No request: provenance verified the cached response just above.
        cache_key = hashlib.sha256(info["url"].encode()).hexdigest()
        raw = parse_alto((client.cache / f"{cache_key}.body").read_bytes())
        cleaned, operations = clean_text(raw)
        return bool(
            record["raw_text"] == raw
            and record["cleaned_text"] == cleaned
            and record["cleaning_operations"] == operations
        )
    except (GallicaError, OSError, ValueError, TypeError, KeyError, OverflowError):
        return False


def recommended_documents(
    manifest: Path,
    ark: str | None,
    all_recommended: bool,
    end_page: int | None,
    max_pages: int | None,
) -> list[str]:
    if ark and all_recommended:
        raise GallicaError("Use --ark or --all-recommended, not both")
    if not ark and not all_recommended and end_page is None and max_pages is None:
        raise GallicaError("Unbounded ingestion requires --ark or --all-recommended")
    data = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    selected = [
        ark_id(row["ark"]) for row in data["candidates"] if row.get("decision") == "recommend"
    ]
    if not selected or len(selected) != len(set(selected)):
        raise GallicaError("Manifest must contain unique recommended ARKs")
    if ark:
        requested = ark_id(ark)
        if requested not in selected:
            raise GallicaError("Requested ARK is not marked decision: recommend")
        return [requested]
    return selected


def load_checkpoint(path: Path) -> Page:
    lines = path.read_text(encoding="utf-8").splitlines()
    if len(lines) != 1:
        raise ValueError("Checkpoint must contain exactly one complete JSON object")
    value: Any = json.loads(lines[0])
    if not isinstance(value, dict):
        raise ValueError("Checkpoint is not a JSON object")
    return value


def quarantine(path: Path) -> None:
    # Preserve corrupt/partial evidence rather than treating it as successful OCR.
    suffix = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%f")
    path.rename(path.with_suffix(f".corrupt-{suffix}"))


def inspect_pages(records: list[Page]) -> tuple[list[Page], dict[str, Any]]:
    header_counts: Counter[str] = Counter()
    footer_counts: Counter[str] = Counter()
    output = []
    for ark in sorted({p["document_ark"] for p in records}):
        group = [p for p in records if p["document_ark"] == ark]
        headers = frequent_boundaries([p["candidate_headers"] for p in group])
        footers = frequent_boundaries([p["candidate_footers"] for p in group])
        header_counts.update({f"{ark}: {k}": v for k, v in headers.items()})
        footer_counts.update({f"{ark}: {k}": v for k, v in footers.items()})
        for original in group:
            page = dict(original)
            flags = [f for f in page["quality_flags"] if not f.startswith("potential_repeated_")]
            for kind, counts in [("header", headers), ("footer", footers)]:
                if any(counts[line.casefold()] >= 3 for line in page[f"candidate_{kind}s"]):
                    flags.append(f"potential_repeated_{kind}")
            page["quality_flags"] = flags
            output.append(seal(page))
    output.sort(key=lambda p: (p["document_ark"], p["physical_page"]))
    counts = Counter(flag for p in output for flag in p["quality_flags"])
    return output, {
        "completed_pages": len(output),
        "flagged_pages": sum(bool(p["quality_flags"]) for p in output),
        "flags": dict(counts),
        "raw_characters": sum(len(p["raw_text"]) for p in output),
        "cleaned_characters": sum(len(p["cleaned_text"]) for p in output),
        "raw_tokens": sum(len(WORD.findall(p["raw_text"])) for p in output),
        "cleaned_tokens": sum(len(WORD.findall(p["cleaned_text"])) for p in output),
        "changed_pages": sum(p["raw_text"] != p["cleaned_text"] for p in output),
        "cleaning_operations": dict(
            Counter(operation for p in output for operation in p["cleaning_operations"])
        ),
        "candidate_headers": sorted(header_counts.items(), key=lambda item: (-item[1], item[0]))[
            :10
        ],
        "candidate_footers": sorted(footer_counts.items(), key=lambda item: (-item[1], item[0]))[
            :10
        ],
    }


def inspection_report(records: list[Page], stats: dict[str, Any], run: dict[str, Any]) -> str:
    lines = [
        "# ALTO ingestion inspection",
        "",
        f"Generated {run['finished_at']}.",
        "",
        f"Documents: {', '.join(run['documents'])}. Physical bounds: "
        f"{run['start_page']}–{run['end_page'] or 'last'}; global page cap: "
        f"{run['max_pages'] or 'none'}.",
        "",
        "| Run measurement | Count |",
        "| --- | ---: |",
        f"| Pages considered/attempted (including resume checks) | {run['considered']} |",
        f"| Newly retrieved/converted this run | {run['retrieved']} |",
        f"| Valid checkpoints resumed | {run['resumed']} |",
        f"| Page-level failures this run | {len(run['failures'])} |",
        f"| Corrupt/stale checkpoints quarantined | {run['quarantined']} |",
        f"| Interrupted | {run['interrupted']} |",
        "",
        "Newly retrieved means converted from a verified response, possibly already cached; "
        "it does not assert a new network download. The export contains all valid checkpoints "
        "in this output directory, including earlier runs.",
        "",
        "| Export measurement | Count |",
        "| --- | ---: |",
    ]
    for key in [
        "completed_pages",
        "flagged_pages",
        "raw_characters",
        "cleaned_characters",
        "raw_tokens",
        "cleaned_tokens",
        "changed_pages",
    ]:
        lines.append(f"| {key} | {stats[key]} |")
    lines += [
        "",
        "Tokens are Unicode word tokens (the same regex as the cleaning inspector), "
        "not model tokens. Counts include headers/footers because no repeated text is removed.",
        "",
        "## Quality flags",
        "",
        "| Flag | Pages |",
        "| --- | ---: |",
    ]
    for key in [
        "blank",
        "very_short",
        "table_like",
        "unusually_fragmented",
        "replacement_character",
        "potential_repeated_header",
        "potential_repeated_footer",
    ]:
        lines.append(f"| {key} | {stats['flags'].get(key, 0)} |")
    lines += [
        "",
        "Blank: whitespace only. Very short: nonblank and fewer than 100 stripped "
        "characters or 20 words. Table-like: at least four nonempty lines and either "
        "25% numeric nonspace characters or 60% of lines with two numeric positions. "
        "Unusually fragmented: at least 20 words and fragment ratio >8%. "
        "These are review flags, not definitive OCR accuracy scores.",
        "",
        "## Frequent candidate headers and footers",
        "",
        "Candidates come from the first/last two nonempty lines with at least four letters "
        "and at most 100 characters. Exact case-folded matches on at least three distinct "
        "pages in the same document are flagged, never removed. Running OCR errors can "
        "obscure repeats; ordinary prose at page boundaries can be a false positive.",
        "",
    ]
    for kind in ["headers", "footers"]:
        lines += [f"### {kind.capitalize()}", ""]
        values = stats[f"candidate_{kind}"]
        lines += [f"- {value!r}: {count} page(s)" for value, count in values] or ["None."]
        lines.append("")
    lines += [
        "## Cleaning and representative raw / cleaned examples",
        "",
        "Only NFC normalization, NBSP/narrow-NBSP replacement, and conservative lowercase "
        "line-end hyphen joining are applied. Known compound prefixes and ambiguous cases "
        "are preserved. No spelling correction or header/footer removal is performed. "
        "Raw text and physical page identity remain in every record.",
        "",
    ]
    lines += ["Operation counts (number of pages with that exact operation):", ""]
    lines += [
        f"- {operation}: {count}"
        for operation, count in sorted(stats["cleaning_operations"].items())
    ] or ["None."]
    lines.append("")
    changed = [p for p in records if p["raw_text"] != p["cleaned_text"]]
    examples = changed[:3] + [p for p in records if p["quality_flags"]][:2]
    seen: set[tuple[str, int]] = set()
    for page in examples:
        identity = (page["document_ark"], page["physical_page"])
        if identity in seen:
            continue
        seen.add(identity)
        raw, cleaned = page["raw_text"], page["cleaned_text"]
        offset = next((i for i, (a, b) in enumerate(zip(raw, cleaned, strict=False)) if a != b), 0)
        start = max(0, offset - 100)
        lines += [
            f"### {identity[0]} / physical page {identity[1]}",
            "",
            f"Flags: {', '.join(page['quality_flags']) or 'none'}. "
            f"Operations: {', '.join(page['cleaning_operations']) or 'none'}.",
            "",
            "Raw:",
            "```text",
            raw[start : start + 450] or "[empty]",
            "```",
            "Cleaned:",
            "```text",
            cleaned[start : start + 450] or "[empty]",
            "```",
            "",
        ]
    lines += ["## Page-level failures", ""]
    lines += [
        f"- {f['ark']} / {f.get('physical_page')}: {f['error']}" for f in run["failures"]
    ] or ["None in this run."]
    lines += ["", "## Flagged page index", ""]
    lines += [
        f"- {p['document_ark']} / {p['physical_page']} "
        f"(printed {p['printed_page_label']!r}): {', '.join(p['quality_flags'])}"
        for p in records
        if p["quality_flags"]
    ] or ["None."]
    lines += [
        "",
        "## Provenance and rights",
        "",
        "Each page retains its source URL, title/authors/year, physical number, printed label "
        "(null for NP/unavailable), untouched ALTO-extracted text, cleaned text, operations, "
        "original retrieval timestamp, ALTO/metadata/pagination SHA-256 hashes, cleaning "
        "version, and record integrity hash. Raw API bodies live only in the ignored cache. "
        "Existing valid pages are never replaced with an error response. Missing/unavailable "
        "ALTO is a failure, not a blank page. Successful blank ALTO remains traceable.",
        "",
        "Per-record rights are API statements, not independent licensing clearance. "
        "Verify Gallica reuse terms and attribution before redistribution. These colonial "
        "sources require contextual interpretation; a pilot cannot establish whole-volume "
        "accuracy or eliminate errors in names, numbers, and reading order.",
        "",
    ]
    return "\n".join(lines)


def ingest(
    client: GallicaClient,
    documents: list[str],
    output: Path,
    report: Path,
    *,
    start_page: int = 1,
    end_page: int | None = None,
    max_pages: int | None = None,
) -> dict[str, Any]:
    if start_page < 1 or (end_page is not None and end_page < start_page):
        raise GallicaError("Invalid physical page range")
    if max_pages is not None and max_pages < 1:
        raise GallicaError("--max-pages must be positive")
    output.mkdir(parents=True, exist_ok=True)
    run: dict[str, Any] = {
        "started_at": datetime.now(UTC).isoformat(),
        "documents": documents,
        "start_page": start_page,
        "end_page": end_page,
        "max_pages": max_pages,
        "considered": 0,
        "retrieved": 0,
        "resumed": 0,
        "quarantined": 0,
        "failures": [],
        "interrupted": False,
    }
    with (output / ".ingest.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise GallicaError("Another ingestion is writing this output directory") from exc
        try:
            for ark in documents:
                if max_pages is not None and run["considered"] >= max_pages:
                    break
                try:
                    document = client.metadata(ark)
                    labels = client.pagination_labels(ark)
                    document.page_count = len(labels)
                    if start_page > len(labels) or (
                        end_page is not None and end_page > len(labels)
                    ):
                        raise GallicaError("Requested bounds exceed authoritative pagination")
                    meta_hash = client.provenance("/services/OAIRecord", {"ark": ark})["sha256"]
                    pagination_hash = client.provenance("/services/Pagination", {"ark": ark})[
                        "sha256"
                    ]
                except GallicaError as exc:
                    run["failures"].append({"ark": ark, "physical_page": None, "error": str(exc)})
                    continue
                for number, label in labels.items():
                    if number < start_page or (end_page is not None and number > end_page):
                        continue
                    if max_pages is not None and run["considered"] >= max_pages:
                        break
                    run["considered"] += 1
                    path = output / "pages" / ark / f"f{number:06d}.jsonl"
                    if path.exists():
                        try:
                            old = load_checkpoint(path)
                            if (
                                valid_checkpoint(client, old)
                                and old["document_ark"] == ark
                                and old["physical_page"] == number
                                and old["metadata_sha256"] == meta_hash
                                and old["pagination_sha256"] == pagination_hash
                                and old["printed_page_label"] == label
                            ):
                                run["resumed"] += 1
                                continue
                        except (OSError, ValueError, TypeError, KeyError):
                            pass
                        quarantine(path)
                        run["quarantined"] += 1
                    try:
                        raw = client.alto(ark, number)
                        info = client.provenance("/RequestDigitalElement", alto_params(ark, number))
                        record = page_record(
                            document, number, label, raw, info, meta_hash, pagination_hash
                        )
                        atomic_write(path, encoded(record) + b"\n")
                        run["retrieved"] += 1
                        print(f"{ark} f{number}: saved", flush=True)
                    except GallicaError as exc:
                        run["failures"].append(
                            {"ark": ark, "physical_page": number, "error": str(exc)}
                        )
                        print(f"{ark} f{number}: failed: {exc}", flush=True)
        except KeyboardInterrupt:
            run["interrupted"] = True
        finally:
            # Checkpoints are authoritative, so SIGKILL/power loss is also recoverable even
            # if this export/report finalization never runs. Ignore abandoned temp files.
            records = []
            for checkpoint in sorted((output / "pages").glob("*/*.jsonl")):
                try:
                    record = load_checkpoint(checkpoint)
                    if valid_checkpoint(client, record):
                        records.append(record)
                except (OSError, ValueError, TypeError, KeyError):
                    pass
            records, stats = inspect_pages(records)
            atomic_chunks(output / "corpus.jsonl", (encoded(p) + b"\n" for p in records))
            run["finished_at"] = datetime.now(UTC).isoformat()
            run["inspection"] = stats
            atomic_write(output / "run.json", encoded(run) + b"\n")
            atomic_write(report, inspection_report(records, stats, run).encode("utf-8"))
    return run


def seed_checkpoints(source: Path, output: Path, documents: list[str]) -> int:
    """Copy successful checkpoints to a NEW run; never mutate source or existing targets."""
    if source.resolve() == output.resolve():
        raise GallicaError("Seed and output directories must differ")
    copied = 0
    for ark in documents:
        for path in sorted((source / "pages" / ark).glob("*.jsonl")):
            record = load_checkpoint(path)
            if (
                record.get("document_ark") != ark
                or record.get("record_sha256") != seal(record)["record_sha256"]
            ):
                raise GallicaError(f"Invalid seed checkpoint: {path}")
            target = output / "pages" / ark / path.name
            if not target.exists():
                atomic_write(target, path.read_bytes())
                copied += 1
    return copied
