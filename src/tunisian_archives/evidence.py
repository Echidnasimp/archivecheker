"""Explicit metadata-only rebinding of already reviewed, hash-identical text."""

import hashlib
import json
from pathlib import Path
from typing import Any

from .gallica import GallicaError
from .indexing import text_aggregate_sha256
from .pilot_validation import load_pilot
from .storage import atomic_write
from .text_cleaning import CLEANING_VERSION


def rebind_evidence(source: Path, reference: Path, corpus: Path, output: Path) -> dict[str, Any]:
    if output.exists() or output.resolve() in {source.resolve(), reference.resolve()}:
        raise GallicaError("Use a new evidence output; preserve the original reviewed artifacts")
    evidence: dict[str, Any] = json.loads(source.read_text())
    reviewed = json.loads(reference.read_text())
    if evidence.get("ark") != reviewed.get("ark") or evidence.get("corpus_sha256") != reviewed.get(
        "corpus_sha256"
    ):
        raise GallicaError("Evidence and semantic reference describe different reviewed corpora")
    rows = load_pilot(corpus, reviewed["ark"])
    if (
        reviewed.get("cleaning_version") != CLEANING_VERSION
        or reviewed.get("raw_content_sha256") != text_aggregate_sha256(rows, "raw_text")
        or reviewed.get("cleaned_content_sha256") != text_aggregate_sha256(rows, "cleaned_text")
    ):
        raise GallicaError("Reviewed text or cleaning version changed; manual review is required")
    result = {
        **evidence,
        "corpus_sha256": hashlib.sha256(corpus.read_bytes()).hexdigest(),
        "rebound_from": str(source),
        "original_corpus_sha256": evidence["corpus_sha256"],
        "rebind_method": (
            "Explicit metadata-only rebind after exact page-framed raw/cleaned "
            "content comparison; no new semantic approval."
        ),
    }
    atomic_write(output, (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode())
    return result
