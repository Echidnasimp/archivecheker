import hashlib
import json

from test_policy_v2 import evidence

from tunisian_archives.corpus import encoded, seal
from tunisian_archives.index_normalization import INDEX_NORMALIZATION_VERSION, policy_metadata
from tunisian_archives.index_quality import (
    INDEX_POLICY_VERSION,
    decisions_for_pages,
    decisions_hash,
    evaluate_index_quality,
    required_review_ids,
)
from tunisian_archives.pilot_validation_v2 import evaluate_pilot_v2
from tunisian_archives.text_cleaning import clean_text


def index_review(path):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    decisions = decisions_for_pages(rows)
    required = required_review_ids(decisions)
    return {
        "ark": rows[0]["document_ark"],
        "corpus_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "policy_version": INDEX_POLICY_VERSION,
        "index_normalization_version": INDEX_NORMALIZATION_VERSION,
        "normalization_policy": policy_metadata(),
        "decisions_sha256": decisions_hash(decisions),
        "false_concatenation_observed": False,
        "decision_checks": [
            {
                **d,
                "reviewed": True,
                "false_concatenation": False,
                "verdict": "correct_join" if d["category"] == "join" else "retain_flagged",
                "notes": "Synthetic manual review; not historical evidence.",
            }
            for d in decisions
            if d["decision_id"] in required
        ],
    }


def test_index_gate_does_not_change_historical_v2_result(tmp_path):
    path, ann, old = evidence(tmp_path)
    old["hyphenation"]["systematic_false_joining"] = True
    before = evaluate_pilot_v2(path, "test123", ann, old)
    assert not before["passed"]
    result = evaluate_index_quality(path, ann, old, index_review(path), failures=[])
    assert result["passed"]
    assert evaluate_pilot_v2(path, "test123", ann, old) == before


def test_unreviewed_unresolved_case_blocks_new_gate(tmp_path):
    path, ann, old = evidence(tmp_path)
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    rows[1]["raw_text"] += "\nzzunknown-\nqqunknown"
    rows[1]["cleaned_text"] = clean_text(rows[1]["raw_text"])[0]
    rows[1] = seal(rows[1])
    path.write_bytes(b"".join(encoded(p) + b"\n" for p in rows))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    ann["corpus_sha256"] = old["corpus_sha256"] = digest
    review = index_review(path)
    assert evaluate_index_quality(path, ann, old, review, failures=[])["passed"]
    review["decision_checks"] = [c for c in review["decision_checks"] if not c["unresolved"]]
    result = evaluate_index_quality(path, ann, old, review, failures=[])
    assert not result["passed"]
    assert result["unreviewed_unresolved"]


def test_recorded_false_concatenation_and_stale_review_block_gate(tmp_path):
    path, ann, old = evidence(tmp_path)
    review = index_review(path)
    review["decision_checks"][0]["false_concatenation"] = True
    assert not evaluate_index_quality(path, ann, old, review, failures=[])["passed"]
    review = index_review(path)
    review["decisions_sha256"] = "0" * 64
    assert not evaluate_index_quality(path, ann, old, review, failures=[])["passed"]


def test_nonhyphen_body_failure_cannot_be_overridden(tmp_path):
    path, ann, old = evidence(tmp_path, prose=29)
    assert not evaluate_index_quality(path, ann, old, index_review(path), failures=[])["passed"]
