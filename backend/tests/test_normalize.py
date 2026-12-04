from app.normalize import normalize_text, tokenize


def test_normalize_trims_collapses_and_lowercases():
    assert normalize_text(" San  Jose ") == "san jose"


def test_tokenize_drops_punctuation_and_case():
    assert tokenize("Pet-friendly! Near METRO") == {"pet", "friendly", "near", "metro"}


def test_token_empty_string():
    assert tokenize("") == frozenset()
