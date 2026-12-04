import copy

import pytest

from tunisian_archives import index_normalization as normalization
from tunisian_archives.corpus_lock import jsonl_hash
from tunisian_archives.index_normalization import (
    CONFIDENCE_MARGIN,
    INDEX_NORMALIZATION_VERSION,
    normalize_index,
    policy_metadata,
)
from tunisian_archives.indexing import create_index_view
from tunisian_archives.text_cleaning import CLEANING_VERSION, clean_text


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("soixante-\ndix", "soixante-dix"),
        ("cinquante-\ncinq", "cinquante-cinq"),
        ("dix- -\nsept", "dix-sept"),
        ("salaire- -\nrecord", "salaire-record"),
        ("celle-\nci", "celle-ci"),
        ("celui-\nlà", "celui-là"),
        ("eux-\nmêmes", "eux-mêmes"),
        ("main-\ntenant", "maintenant"),
        ("pro-\nvince", "province"),
        ("habi-\ntants", "habitants"),
        ("conqué-\nrants", "conquérants"),
        ("voyons- -\nnous", "voyons-nous"),
        ("a- -\nt-il", "a-t-il"),
        ("fonction-\nnai-\nres", "fonctionnaires"),
        ("quel-\nques-uns", "quelques-uns"),
    ],
)
def test_general_lexical_and_structural_decisions(raw, expected):
    text, decisions = normalize_index(raw, ark="synthetic", physical_page=8)
    assert text == expected
    assert len(decisions) == 1
    decision = decisions[0]
    assert decision["source_text"] == raw
    assert decision["physical_page"] == 8
    assert decision["document_ark"] == "synthetic"
    assert decision["index_normalization_version"] == INDEX_NORMALIZATION_VERSION
    assert decision["result"] == expected
    assert set(decision["scores"]) == {"joined_zipf", "hyphenated_zipf"}
    if decision["category"] == "join":
        assert (
            decision["scores"]["joined_zipf"] - decision["scores"]["hyphenated_zipf"]
            >= CONFIDENCE_MARGIN
        )


def test_uncertain_evidence_preserves_single_hyphen_and_flags(monkeypatch):
    monkeypatch.setattr(
        normalization, "lexical_score", lambda word: 3.0 if "-" not in word else 2.5
    )
    text, decisions = normalize_index("zzword- -\nqqword")
    assert text == "zzword-qqword"
    assert decisions[0]["category"] == "unresolved"
    assert decisions[0]["unresolved"] is True


def test_low_scores_cannot_authorize_join(monkeypatch):
    monkeypatch.setattr(normalization, "lexical_score", lambda word: 1.99 if "-" not in word else 0)
    text, decisions = normalize_index("zzword-\nqqword")
    assert text == "zzword-qqword"
    assert decisions[0]["category"] == "unresolved"


def test_every_multi_break_boundary_is_recorded_and_offsets_are_traceable():
    raw = "Un mot fonction-\nnai-\nres. Puis habi- -\ntants."
    text, decisions = normalize_index(raw)
    assert "fonctionnaires" in text and "habitants" in text
    assert sum(d["boundary_count"] for d in decisions) == 3
    for d in decisions:
        assert raw[d["source_start"] : d["source_end"]] == d["source_text"]
    assert normalize_index(raw) == (text, decisions)


def test_unicode_normalization_is_independent_of_archival_cleaner():
    assert normalize_index("e\u0301cole\u00a0et\u202fpro-\nvince")[0] == "école et province"
    assert CLEANING_VERSION == "1br.3"
    assert clean_text("soixante-\ndix")[0] == "soixantedix"


def test_dependency_change_refused(monkeypatch):
    monkeypatch.setattr(normalization, "version", lambda package: "different")
    with pytest.raises(ValueError, match="Expected wordfreq"):
        normalize_index("texte")


def test_new_index_uses_raw_text_and_preserves_every_archival_field():
    from test_indexing import evidence, pages

    rows = pages()
    for row in rows:
        row["cleaning_version"] = CLEANING_VERSION
        row["raw_text"] += "\nsalaire- -\nrecord et habi-\ntants"
    before = copy.deepcopy(rows)
    annotations, approvals = evidence(rows)
    included, _, _ = create_index_view(
        rows, annotations, approvals, index_normalization_version=INDEX_NORMALIZATION_VERSION
    )
    assert rows == before
    assert jsonl_hash(rows) == jsonl_hash(before)
    assert "salaire-record et habitants" in included[0]["index_text"]
    assert "Historical cleaned evidence" not in included[0]["index_text"]
    assert "LA TUNISIE" not in included[0]["index_text"]
    assert included[0]["archival_cleaning_version"] == CLEANING_VERSION
    assert included[0]["normalization_policy"] == policy_metadata()


def test_quoted_word_boundary_is_not_skipped():
    text, decisions = normalize_index("'Con- -\nstantinople")
    assert text == "'Constantinople"
    assert decisions[0]["source_text"] == "'Con- -\nstantinople"


def test_uncovered_alphabetic_boundary_refuses_silent_processing(monkeypatch):
    import re

    monkeypatch.setattr(normalization, "CANDIDATE", re.compile(r"(?!)"))
    with pytest.raises(ValueError, match="Uncovered alphabetic"):
        normalize_index("habi-\ntants")
