"""Text normalizer, search folding, elision-aware tokenizer, number expander."""

import re
import unicodedata
from typing import List

from .nums import to_words

_APOSTROPHES = "\u2019\u2018\u02bc\u02bb`\u00b4\u2032"
_APOS_RE = re.compile("[" + re.escape(_APOSTROPHES) + "]")
_INVISIBLE_RE = re.compile("[\u200b\u200c\u200d\u2060\ufeff\u00ad]")
_SPACE_RE = re.compile(r"[\s\u00a0\u2007\u202f]+")
_WORD_RE = re.compile(r"[^\W_]+(?:'[^\W_]+)*")
_DIGITS_RE = re.compile(r"[0-9]+")


def normalize(text: str) -> str:
    """Canonical form: NFC, one apostrophe character, single spaces, trimmed.

    Case is kept. Invisible characters (zero-width, soft hyphen) are removed.
    """
    s = unicodedata.normalize("NFC", text)
    s = _INVISIBLE_RE.sub("", s)
    s = _APOS_RE.sub("'", s)
    s = _SPACE_RE.sub(" ", s)
    return s.strip()


def fold(text: str) -> str:
    """Search key: normalize, lower-case and drop accents and tone marks."""
    s = unicodedata.normalize("NFD", normalize(text).lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return unicodedata.normalize("NFC", s)


def tokens(text: str) -> List[str]:
    """Split into words, keeping the elision apostrophe on the left piece.

    ``tokens("n'amajana abiri")`` is ``["n'", "amajana", "abiri"]``.
    """
    out = []  # type: List[str]
    for word in _WORD_RE.findall(normalize(text)):
        if "'" in word:
            pieces = word.split("'")
            out.extend(p + "'" for p in pieces[:-1])
            out.append(pieces[-1])
        else:
            out.append(word)
    return out


def expand_numbers(text: str) -> str:
    """Replace each run of ASCII digits with Kirundi words (for speech output).

    Remove thousands separators first. Numbers above 999,999,999,999 are left
    alone.
    """
    def repl(m):
        s = m.group(0)
        t = s.lstrip("0")
        return s if len(t) > 12 else to_words(int(t or "0"))

    return _DIGITS_RE.sub(repl, text)
