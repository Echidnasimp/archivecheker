import hashlib
import json

import pytest

from tunisian_archives.corpus import encoded, seal
from tunisian_archives.gallica import GallicaError
from tunisian_archives.pilot_validation import evaluate_pilot

PROSE = "Texte de test synthétique suffisamment long pour représenter une page de prose. " * 8


def fixture(tmp_path, *, blanks=0, shorts=0, missing=False):
    records = []
    for number in range(1, 61):
        raw = "" if number <= blanks else "Titre bref" if number <= blanks + shorts else PROSE
        records.append(seal({"document_ark": "test123", "physical_page": number, "raw_text": raw}))
    path = tmp_path / "corpus.jsonl"
    path.write_bytes(
        b"".join(encoded(p) + b"\n" for p in records[:-1] if missing)
        if missing
        else b"".join(encoded(p) + b"\n" for p in records)
    )
    review = {
        "corpus_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "pages_reviewed": [1, 10, 30, 60],
        "notes": "Synthetic review, no real document claims.",
        "reading_order_pass": True,
        "hyphenation_pass": True,
        "readability_pass": True,
    }
    return path, review


def test_exactly_90_percent_passes_without_dropping_covers(tmp_path):
    path, review = fixture(tmp_path, blanks=3, shorts=3)
    result = evaluate_pilot(path, "test123", review)
    assert result["passed"]
    assert result["nonempty_nonshort_pages"] == 54
    assert result["blank_pages"] == 3
    assert result["short_pages"] == 3


def test_below_threshold_cannot_be_forced_by_good_manual_review(tmp_path):
    path, review = fixture(tmp_path, blanks=4, shorts=3)
    result = evaluate_pilot(path, "test123", review)
    assert not result["passed"]
    assert result["nonempty_nonshort_pages"] == 53


@pytest.mark.parametrize("field", ["reading_order_pass", "hyphenation_pass", "readability_pass"])
def test_semantic_review_failure_stops_gate(tmp_path, field):
    path, review = fixture(tmp_path)
    review[field] = False
    assert not evaluate_pilot(path, "test123", review)["passed"]


def test_unreviewed_or_changed_corpus_does_not_pass(tmp_path):
    path, review = fixture(tmp_path)
    assert not evaluate_pilot(path, "test123", {})["passed"]
    review["corpus_sha256"] = "0" * 64
    assert not evaluate_pilot(path, "test123", review)["passed"]


def test_missing_page_and_forged_checksum_fail(tmp_path):
    path, review = fixture(tmp_path, missing=True)
    result = evaluate_pilot(path, "test123", review)
    assert result["missing_pages"] == [60]
    assert not result["passed"]
    row = json.loads(path.read_text().splitlines()[0])
    row["raw_text"] += "corrupted"
    path.write_text(json.dumps(row) + "\n")
    with pytest.raises(GallicaError, match="checksum"):
        evaluate_pilot(path, "test123", review)


def test_early_stop_when_remaining_pages_cannot_repair_quota(tmp_path):
    path, review = fixture(tmp_path, blanks=5, shorts=4)
    # 19 saved pages; all 41 not yet ingested pages are generously assumed good.
    path.write_bytes(b"\n".join(path.read_bytes().splitlines()[:19]) + b"\n")
    review["corpus_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    result = evaluate_pilot(path, "test123", review)
    assert result["maximum_possible_nonempty_nonshort_pages"] == 51
    assert result["maximum_possible_nonempty_nonshort_ratio"] == 0.85
    assert result["quota_irrecoverably_failed"]
    assert result["status"] == "failed"
    assert not result["passed"]


def test_incomplete_pilot_is_not_automatically_rejected_for_unattempted_pages(tmp_path):
    path, review = fixture(tmp_path, missing=True)
    result = evaluate_pilot(path, "test123", review)
    assert result["maximum_possible_nonempty_nonshort_pages"] == 60
    assert not result["quota_irrecoverably_failed"]
    assert result["status"] == "incomplete"


def test_validation_cli_never_connects(tmp_path, monkeypatch):
    from tunisian_archives.cli import main

    path, review = fixture(tmp_path)
    review_path = tmp_path / "review.json"
    review_path.write_text(json.dumps(review))
    output = tmp_path / "gate.json"
    monkeypatch.setattr(
        "sys.argv",
        [
            "tunisian-archives",
            "validate-pilot",
            "--ark",
            "test123",
            "--corpus",
            str(path),
            "--review",
            str(review_path),
            "--output",
            str(output),
        ],
    )

    def forbidden(*args, **kwargs):
        raise AssertionError("Pilot validation must never connect to Gallica")

    monkeypatch.setattr("tunisian_archives.cli.GallicaClient", forbidden)
    assert main() == 0
    assert json.loads(output.read_text())["passed"]


def test_interruption_is_not_misreported_as_an_api_failure(tmp_path):
    path, review = fixture(tmp_path, missing=True)
    review["recorded_api_failures"] = 0
    result = evaluate_pilot(path, "test123", review)
    assert result["gates"]["no_unrecovered_api_failures"]
    assert not result["gates"]["complete_page_evidence"]
    assert result["status"] == "incomplete"
