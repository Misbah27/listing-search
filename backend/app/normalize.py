import re

_WORD_RE = re.compile(r"[a-z0-9]+")


def normalize_text(value: str) -> str:
    """Trim, collapse inner whitespace and lowecase,  'San Jose' -> 'san jose'"""
    return " ".join(value.split()).casefold()


def tokenize(text: str) -> frozenset[str]:
    """Split text into lowercase words,
    dropping punctuation 'Pet-friendly!' -> {'pet', 'friendly'}"""
    return frozenset(_WORD_RE.findall(text.casefold()))
