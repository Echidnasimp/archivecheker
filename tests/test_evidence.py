import hashlib
import json

import pytest

from tunisian_archives.corpus import encoded, seal
from tunisian_archives.evidence import rebind_evidence
from tunisian_archives.gallica import GallicaError
from tunisian_archives.indexing import text_aggregate_sha256
from tunisian_archives.text_cleaning import CLEANING_VERSION


def test_metadata_only_rebind_preserves_original_and_rejects_text_changes(tmp_path):
    rows = [
        seal(
            {
                "document_ark": "test123",
                "physical_page": 1,
                "raw_text": "Reviewed source prose",
                "cleaned_text": "Reviewed source prose",
                "retrieved_at": "old",
            }
        )
    ]
    corpus = tmp_path / "corpus.jsonl"
    corpus.write_bytes(b"".join(encoded(p) + b"\n" for p in rows))
    reference = {
        "ark": "test123",
        "corpus_sha256": hashlib.sha256(corpus.read_bytes()).hexdigest(),
        "cleaning_version": CLEANING_VERSION,
        "raw_content_sha256": text_aggregate_sha256(rows, "raw_text"),
        "cleaned_content_sha256": text_aggregate_sha256(rows, "cleaned_text"),
    }
    source = tmp_path / "review.json"
    source.write_text(json.dumps(reference))
    original = source.read_bytes()
    rows[0] = seal({**rows[0], "retrieved_at": "new"})
    corpus.write_bytes(b"".join(encoded(p) + b"\n" for p in rows))
    result = rebind_evidence(source, source, corpus, tmp_path / "new-review.json")
    assert source.read_bytes() == original
    assert result["corpus_sha256"] != reference["corpus_sha256"]
    rows[0] = seal({**rows[0], "raw_text": "Changed historical words"})
    corpus.write_bytes(b"".join(encoded(p) + b"\n" for p in rows))
    with pytest.raises(GallicaError, match="manual review"):
        rebind_evidence(source, source, corpus, tmp_path / "bad-review.json")
    with pytest.raises(GallicaError, match="preserve"):
        rebind_evidence(source, source, corpus, source)
