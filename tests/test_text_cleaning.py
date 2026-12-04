import pytest

from tunisian_archives.text_cleaning import clean_text, frequent_boundaries, quality_flags


def test_unicode_and_spaces_preserve_raw():
    raw = "e\u0301te\u0301\u00a0en\u202fTunisie"
    cleaned, operations = clean_text(raw)
    assert cleaned == "été en Tunisie"
    assert operations == ["unicode_nfc", "normalize_nonbreaking_spaces"]
    assert raw == "e\u0301te\u0301\u00a0en\u202fTunisie"


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("pério-\ndiquement", "périodiquement"),
        ("com- -\npagnons", "compagnons"),
        ("agri-\r\nculture", "agriculture"),
    ],
)
def test_clear_hyphenation(raw, expected):
    cleaned, operations = clean_text(raw)
    assert cleaned == expected
    assert operations == ["join_clear_line_end_hyphenation:1"]


@pytest.mark.parametrize(
    "raw",
    [
        "1881-\n1939",
        "Jean-\nLouis",
        "sous-\nsol",
        "franco-\ntunisien",
        "pério-\n Diquement",
        "anti-\ncolonial",
        "l'agri-\nculture",
        "mot-\navec-trait",
        "12agri-\nculture",
        "agri-\nCulture",
        "pério-\n\ndiquement",
    ],
)
def test_ambiguous_hyphenation_preserved(raw):
    assert clean_text(raw) == (raw, [])


def test_no_spelling_correction_or_unusual_text_removal():
    raw = "1A TCMSIE\nprotitable ~r~s Af<rs étrange"
    assert clean_text(raw) == (raw, [])


def test_blank_short_and_table_flags():
    assert quality_flags(" \n\t") == ["blank"]
    assert quality_flags("Page de titre") == ["very_short"]
    assert "table_like" in quality_flags("Année 1881 14 29\n1882 52 73\n1883 94 82\n1884 55 96")
    assert "unusually_fragmented" in quality_flags(" ".join(["x z"] * 20))
    prose = "La Tunisie présente des descriptions historiques et politiques détaillées.\n" * 8
    assert quality_flags(prose) == []


def test_boundary_counts_are_distinct_pages():
    assert frequent_boundaries([["LA TUNISIE", "La Tunisie"], ["LA TUNISIE"]]) == {"la tunisie": 2}


@pytest.mark.parametrize(
    "raw", ["cette- -\nrégion", "porte-\nmonnaie", "peut-\nêtre", "bien-\nêtre", "nord-\nouest"]
)
def test_known_compounds_and_evidenced_false_join_are_preserved(raw):
    assert clean_text(raw) == (raw, [])


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("voyons- -\nnous", "voyons-nous"),
        ("a- -\nt-il", "a-t-il"),
        ("a-\nt-il", "a-t-il"),
        ("répondit- -\nil", "répondit-il"),
    ],
)
def test_french_inversion_preserves_lexical_hyphen(raw, expected):
    saved = raw
    cleaned, operations = clean_text(raw)
    assert cleaned == expected
    assert "preserve_french_inversion:1" in operations
    assert raw == saved


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("habi- -\ntants", "habitants"),
        ("avr-\nil", "avril"),
        ("sole-\nil", "soleil"),
    ],
)
def test_subject_like_word_fragments_still_join(raw, expected):
    assert clean_text(raw)[0] == expected


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("celui- -\nlà", "celui-là"),
        ("eux- -\nmêmes", "eux-mêmes"),
        ("celle-\nci", "celle-ci"),
        ("nous- -\nmêmes", "nous-mêmes"),
        ("dites- -\nvous", "dites-vous"),
    ],
)
def test_grammatical_hyphens_are_retained(raw, expected):
    assert clean_text(raw)[0] == expected


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("au- -\ndessous", "au-dessous"),
        ("au-\ndessus", "au-dessus"),
        ("ci- -\ndessous", "ci-dessous"),
        ("là-\nbas", "là-bas"),
        ("au-\nteur", "auteur"),
    ],
)
def test_spatial_lexical_hyphens_and_noncompound_fragments(raw, expected):
    assert clean_text(raw)[0] == expected
