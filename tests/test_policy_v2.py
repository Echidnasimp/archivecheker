import hashlib

from tunisian_archives.corpus import encoded, seal
from tunisian_archives.pilot_validation_v2 import (
    POLICY_VERSION,
    deterministic_sample,
    evaluate_pilot_v2,
)
from tunisian_archives.text_cleaning import CLEANING_VERSION, clean_text

PROSE = (
    "La Tunisie présente des descriptions historiques et politiques détaillées.\n" * 8
    + "habi- -\ntants"
)


def evidence(tmp_path, *, prose=40, bad=0):
    ark = "test123"
    records = []
    annotations = []
    for number in range(1, 61):
        category = (
            "body_prose"
            if number <= prose
            else "empty_or_unreadable_body"
            if number <= prose + bad
            else "illustration_or_caption"
        )
        body = category in {"body_prose", "empty_or_unreadable_body"}
        raw = PROSE if category == "body_prose" else ""
        url = f"https://gallica.bnf.fr/ark:/12148/{ark}/f{number}"
        records.append(
            seal(
                {
                    "document_ark": ark,
                    "physical_page": number,
                    "raw_text": raw,
                    "cleaned_text": clean_text(raw)[0],
                    "cleaning_version": CLEANING_VERSION,
                    "source_url": url,
                }
            )
        )
        annotations.append(
            {
                "physical_page": number,
                "category": category,
                "source_url": url,
                "contains_body_prose": body,
                "ocr_usable": category == "body_prose",
                "justification": "Synthetic manually reviewed scan evidence.",
                "scan": {"reviewed": True, "sha256": "a" * 64, "url": url + ".thumbnail"},
            }
        )
    path = tmp_path / "corpus.jsonl"
    path.write_bytes(b"".join(encoded(p) + b"\n" for p in records))
    common = {
        "ark": ark,
        "policy_version": POLICY_VERSION,
        "corpus_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    ann = {**common, "pages": annotations}
    review = {
        **common,
        "prose_checks": [
            {
                "physical_page": n,
                "readable": True,
                "reading_order_ok": True,
                "notes": "Synthetic review",
            }
            for n in range(1, prose + 1)
        ],
        "hyphenation": {
            "cleaning_version": CLEANING_VERSION,
            "systematic_false_joining": False,
            "notes": "Synthetic demonstration, not a real OCR claim.",
            "examples": [
                {
                    "physical_page": 1,
                    "raw": "habi- -\ntants",
                    "cleaned": "habitants",
                    "classification": "clearly_correct",
                    "reason": "Synthetic",
                }
            ],
        },
    }
    return path, ann, review


def test_v2_excludes_confirmed_illustrations_from_prose_denominator(tmp_path):
    path, ann, review = evidence(tmp_path)
    result = evaluate_pilot_v2(path, "test123", ann, review)
    assert result["passed"]
    assert result["requested_physical_pages"] == 60
    assert result["confirmed_body_prose_pages"] == 40
    assert result["prose_ocr_ratio"] == 1


def test_blank_scan_prose_counts_against_ocr_gate(tmp_path):
    path, ann, review = evidence(tmp_path, prose=30, bad=4)
    result = evaluate_pilot_v2(path, "test123", ann, review)
    assert result["confirmed_body_prose_pages"] == 34
    assert not result["passed"]
    assert not result["gates"]["at_least_90_percent_confirmed_prose_usable"]


def test_90_percent_boundary_and_minimum_30(tmp_path):
    path, ann, review = evidence(tmp_path, prose=30, bad=3)
    assert evaluate_pilot_v2(path, "test123", ann, review)["passed"]
    path, ann, review = evidence(tmp_path, prose=29)
    assert not evaluate_pilot_v2(path, "test123", ann, review)["passed"]


def test_missing_scan_cannot_be_called_illustration(tmp_path):
    path, ann, review = evidence(tmp_path)
    ann["pages"][-1]["scan"]["reviewed"] = False
    result = evaluate_pilot_v2(path, "test123", ann, review)
    assert not result["passed"]
    assert result["annotation_issues"]


def test_contradictory_body_scan_classification_is_rejected(tmp_path):
    path, ann, review = evidence(tmp_path)
    ann["pages"][-1]["contains_body_prose"] = True
    assert not evaluate_pilot_v2(path, "test123", ann, review)["passed"]


def test_unreviewed_reading_order_or_systematic_false_joins_fail(tmp_path):
    path, ann, review = evidence(tmp_path)
    review["prose_checks"] = []
    assert not evaluate_pilot_v2(path, "test123", ann, review)["passed"]
    path, ann, review = evidence(tmp_path)
    review["hyphenation"]["systematic_false_joining"] = True
    assert not evaluate_pilot_v2(path, "test123", ann, review)["passed"]


def test_content_hash_binds_manual_annotations(tmp_path):
    path, ann, review = evidence(tmp_path)
    ann["corpus_sha256"] = "0" * 64
    assert not evaluate_pilot_v2(path, "test123", ann, review)["passed"]


def test_sample_is_deterministic_and_spans_body():
    values = list(range(11, 60))
    assert deterministic_sample(values) == deterministic_sample(list(reversed(values)))
    assert len(deterministic_sample(values)) == 10
    assert deterministic_sample(values)[0] == 11
    assert deterministic_sample(values)[-1] == 59


def test_explicit_api_failure_is_accounted_but_never_a_pass(tmp_path):
    path, ann, review = evidence(tmp_path)
    rows = path.read_bytes().splitlines()[:-1]
    path.write_bytes(b"\n".join(rows) + b"\n")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    ann["corpus_sha256"] = review["corpus_sha256"] = digest
    ann["pages"] = ann["pages"][:-1]
    result = evaluate_pilot_v2(
        path,
        "test123",
        ann,
        review,
        failures=[{"physical_page": 60, "error": "Synthetic HTTP 403"}],
    )
    assert result["gates"]["physical_pages_accounted"]
    assert not result["gates"]["zero_unrecovered_api_failures"]
    assert result["unrecovered_api_failures"] == [60]
    assert not result["passed"]


def test_unrecovered_document_api_failure_blocks_gate(tmp_path):
    path, ann, review = evidence(tmp_path)
    result = evaluate_pilot_v2(
        path,
        "test123",
        ann,
        review,
        failures=[{"physical_page": None, "error": "Synthetic metadata failure"}],
    )
    assert not result["gates"]["zero_unrecovered_api_failures"]
    assert not result["passed"]
