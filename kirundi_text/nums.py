"""Kirundi numbers: digits to words and words back to digits.

Standard used (see docs/grammar.md):

* Counting forms (no noun): rimwe, kabiri, gatatu, kane, gatanu, gatandatu,
  indwi, umunani, icenda, icumi.
* Joined with "na", which becomes "n'" before a vowel: "mirongo ibiri na rimwe",
  "mirongo ibiri n'icenda".
* Hundreds: ijana, amajana abiri ... amajana icenda.
* Thousands and above: igihumbi, ibihumbi bibiri, miliyoni imwe, miliyari zibiri.
* With a noun class the last unit agrees with the counted noun:
  to_words(3, cls=2) -> "batatu" (abantu batatu).
"""

import re
from typing import Dict, Optional

MAX_VALUE = 10 ** 12 - 1

_VOWELS = "aeiou"

_COUNT = {
    1: "rimwe", 2: "kabiri", 3: "gatatu", 4: "kane", 5: "gatanu",
    6: "gatandatu", 7: "indwi", 8: "umunani", 9: "icenda",
}

# Tens digit after "mirongo" (agrees with class 4, "imirongo").
_TENS = {2: "ibiri", 3: "itatu", 4: "ine", 5: "itanu", 6: "itandatu", 7: "indwi",
         8: "inani", 9: "icenda"}

# The numeral 1 for singular noun classes.
_ONE = {1: "umwe", 3: "umwe", 5: "rimwe", 7: "kimwe", 9: "imwe",
        11: "rumwe", 12: "kamwe", 14: "bumwe", 15: "kumwe"}

# Plural class -> its singular class (used for a trailing 1 in "21 people").
_PLURAL_TO_SINGULAR = {2: 1, 4: 3, 6: 5, 8: 7, 10: 9, 13: 12}

# Numeral prefixes for plural classes (used with the stems below).
_PREFIX = {2: "ba", 4: "i", 6: "a", 8: "bi", 10: "zi", 13: "tu"}
_STEM = {2: "biri", 3: "tatu", 4: "ne", 5: "tanu", 6: "tandatu", 7: "rindwi"}

# 7 is plain "indwi" for these classes (imirongo indwi, amajana indwi) and
# prefix + "rindwi" for the others (barindwi, birindwi).
_INDWI_CLASSES = (4, 6, 10)

# (size, singular word for q == 1, plural noun, class of the plural noun)
_GROUPS = (
    (10 ** 9, "miliyari imwe", "miliyari", 10),
    (10 ** 6, "miliyoni imwe", "miliyoni", 10),
    (1000, "igihumbi", "ibihumbi", 8),
)

PLURAL_CLASSES = tuple(sorted(_PREFIX))
SINGULAR_CLASSES = tuple(sorted(_ONE))


def _join(parts):
    out = parts[0]
    for p in parts[1:]:
        out += (" n'" if p[0] in _VOWELS else " na ") + p
    return out


def _unit(d: int, cls: Optional[int], compound: bool) -> str:
    if cls is None:
        return _COUNT[d]
    if d == 1:
        if cls in _ONE:
            return _ONE[cls]
        if compound and cls in _PLURAL_TO_SINGULAR:
            return _ONE[_PLURAL_TO_SINGULAR[cls]]
        raise ValueError("class %r cannot count exactly one" % (cls,))
    if d in (8, 9):
        return _COUNT[d]
    if cls not in _PREFIX:
        raise ValueError("class %r is not a plural class" % (cls,))
    if d == 7 and cls in _INDWI_CLASSES:
        return _COUNT[7]
    return _PREFIX[cls] + _STEM[d]


def _below_1000(n: int, cls: Optional[int], compound: bool) -> str:
    parts = []
    h, r = divmod(n, 100)
    if h == 1:
        parts.append("ijana")
    elif h > 1:
        parts.append("amajana " + _unit(h, 6, True))
    if r:
        if r == 10:
            parts.append("icumi")
        elif 10 < r < 20:
            parts.append(_join(["cumi", _unit(r - 10, cls, compound)]))
        elif r < 10:
            parts.append(_unit(r, cls, compound))
        else:
            t, u = divmod(r, 10)
            s = "mirongo " + _TENS[t]
            if u:
                s = _join([s, _unit(u, cls, compound)])
            parts.append(s)
    return _join(parts)


def _words(n: int, cls: Optional[int], compound: bool) -> str:
    """Words for 0 < n < 10**12 (no validation)."""
    for size, one_word, noun, gcls in _GROUPS:
        q, rem = divmod(n, size)
        if not q:
            continue
        rest = _words(rem, cls, compound) if rem else ""
        if q == 1:
            word = one_word
        else:
            # A multiplier with hundreds and a teen or unit repeats the noun:
            # 218,000 is "ibihumbi amajana abiri n'ibihumbi cumi n'umunani",
            # which differs from 200,018 "ibihumbi amajana abiri na cumi n'umunani".
            h, r = divmod(q, 100)
            mults = [h * 100, r] if h and 0 < r < 20 else [q]
            word = _join([noun + " " + _below_1000(m, gcls, True) for m in mults])
            if rest:
                last = mults[-1]
                if last % 100 == 0 and 20 <= rem <= 99:
                    # Hundreds then tens: "mirongo" is dropped and the tens
                    # digit keeps its agreeing form. 200,030 is
                    # "ibihumbi amajana abiri n'itatu" and 900,099 is
                    # "ibihumbi amajana cenda n'icenda n'icenda".
                    t, u = divmod(rem, 10)
                    # Seventy is "irindwi" here, because "indwi" is seven.
                    rest = "irindwi" if t == 7 else _TENS[t]
                    if u:
                        rest = _join([rest, _unit(u, cls, compound)])
                    h9 = last // 100
                    if h9 == 9:
                        word = word[:-len(_unit(9, 6, True))] + "cenda"
                    return _join([word, rest])
                # 29,000 "ibihumbi mirongo ibiri n'icenda" vs 20,009
                # "ibihumbi mirongo ibiri na cenda"; 200,009 is
                # "ibihumbi amajana abiri na cenda" because "n'icenda" there
                # would be 90.
                if ((20 <= last % 100 <= 90 and last % 10 == 0 and rem in (8, 9))
                        or (last % 100 == 0 and rem == 9)):
                    rest = "munani" if rem == 8 else "cenda"
                # Anything still readable two ways gets a comma.
                first = rest.split()[0]
                if (last % 100 == 0 and first in _TENS_REV and first != "indwi"):
                    word += ","
                mult = _below_1000(last, gcls, True)
                toks = _tokens(mult + " " + rest)
                if _chunk(toks, 0, _GROUP_NOUNS[noun][1], True)[1] != len(_tokens(mult)):
                    word += ","
        return _join([word, rest]) if rest else word
    return _below_1000(n, cls, compound)


def _class_msg(cls: int, need: str, options) -> str:
    kind = ("a plural" if cls in _PREFIX else "a singular" if cls in _ONE
            else "not a valid")
    return "class %r is %s class; use one of %s for %s" % (
        cls, kind, ", ".join(str(c) for c in options), need)


def to_words(n: int, cls: Optional[int] = None) -> str:
    """Spell ``n`` (-10**12 < n < 10**12) in Kirundi. Negatives start with
    ``haze`` (minus): -6 is ``haze gatandatu``.

    ``cls`` is an optional noun class (1 to 15). Use a singular class (1, 3, 5,
    7, 9, 11, 12, 14, 15) for exactly one and a plural class (2, 4, 6, 8, 10,
    13) for two or more. Without ``cls`` the plain counting form is returned.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    if n < 0:
        if n < -MAX_VALUE:
            raise ValueError("n must be between -%d and %d"
                             % (MAX_VALUE, MAX_VALUE))
        return "haze " + to_words(-n, cls)
    if n > MAX_VALUE:
        raise ValueError("n must be between -%d and %d"
                         % (MAX_VALUE, MAX_VALUE))
    if cls is not None:
        if isinstance(cls, bool) or not isinstance(cls, int):
            raise TypeError("cls must be an int or None")
        if n == 1 and cls not in _ONE:
            raise ValueError(_class_msg(cls, "exactly one", SINGULAR_CLASSES))
        if n >= 2 and cls not in _PREFIX:
            raise ValueError(_class_msg(cls, "two or more", PLURAL_CLASSES))
    if n == 0:
        return "ubusa"
    return _words(n, cls, n > 1)


# ---------------------------------------------------------------- parsing

def _forms(cls: int) -> Dict[str, int]:
    out = {_PREFIX[cls] + _STEM[d]: d for d in (2, 3, 4, 5, 6)}
    out[_unit(7, cls, False)] = 7
    return out


_ALL_UNITS = dict((v, k) for k, v in _COUNT.items())
# After "na" a separate 8 or 9 can drop its first vowel: "ibihumbi mirongo ibiri na cenda".
_ALL_UNITS.update({"munani": 8, "cenda": 9})
for _c in _PREFIX:
    _ALL_UNITS.update(_forms(_c))
for _v in _ONE.values():
    _ALL_UNITS[_v] = 1

_INVARIANT = {"umunani": 8, "icenda": 9}
_HUND_UNITS = dict(_forms(6), munani=8, cenda=9, **_INVARIANT)
_THOUSAND_UNITS = dict(_forms(8), kimwe=1, **_INVARIANT)
_MILLION_UNITS = dict(_forms(10), imwe=1, **_INVARIANT)
_TENS_REV = {v: k for k, v in _TENS.items()}
# "mirongo irindwi" is also in common use for 70; it is read but not produced.
_TENS_REV["irindwi"] = 7
_ALL_UNITS["irindwi"] = 7
_GROUP_NOUNS = {
    "igihumbi": (1000, None),
    "ibihumbi": (1000, _THOUSAND_UNITS),
    "miliyoni": (10 ** 6, _MILLION_UNITS),
    "miliyari": (10 ** 9, _MILLION_UNITS),
}

_APOSTROPHES = "\u2019\u2018\u02bc\u02bb`\u00b4\u2032"


_KNOWN = None


def _unglue(t: str) -> str:
    """Undo a join written without a space or apostrophe: "nabitanu" is
    "na bitanu" and "nicenda" is "n'icenda"."""
    global _KNOWN
    if _KNOWN is None:
        _KNOWN = (set(_ALL_UNITS) | set(_GROUP_NOUNS) | set(_TENS_REV)
                  | set(_DENOMINATOR_LEN)
                  | {"ijana", "amajana", "mirongo", "cumi", "icumi", "ubusa",
                     "zeru", "ibice", "haze"})
    if t in _KNOWN:
        return t
    if t.startswith("na") and t[2:] in _KNOWN:
        return t[2:]
    if t.startswith("n") and t[1:2] in _VOWELS and t[1:] in _KNOWN:
        return t[1:]
    return t


def _tokens(text: str):
    s = text.strip().lower()
    for a in _APOSTROPHES:
        s = s.replace(a, "'")
    s = s.replace(",", " , ")
    out = []
    for t in s.split():
        if t == "na" or t == "n'":
            continue
        if t.startswith("n'"):
            t = t[2:]
        out.append(_unglue(t))
    return out


def _chunk(toks, i, allowed, multiplier=False):
    """Parse one number below 1000 starting at toks[i].

    A multiplier is hundreds, a part below 100, or hundreds with tens and
    units ("amajana icenda na mirongo icenda n'icenda"). Hundreds are never
    followed by a teen or a lone unit inside a multiplier: that is what lets
    "ibihumbi amajana abiri na cumi n'umunani" (200,018) differ from
    "ibihumbi amajana abiri n'ibihumbi cumi n'umunani" (218,000).
    """
    val = 0
    stage = 0
    n = len(toks)
    if i < n and toks[i] == "ijana":
        val += 100
        stage = 1
        i += 1
    elif i < n and toks[i] == "amajana":
        if i + 1 >= n or toks[i + 1] not in _HUND_UNITS:
            raise ValueError("expected a number after 'amajana'")
        val += 100 * _HUND_UNITS[toks[i + 1]]
        stage = 1
        i += 2
    if multiplier and stage == 1 and not (i < n and toks[i] == "mirongo"):
        return val, i
    if stage < 2 and i < n:
        t = toks[i]
        if t == "mirongo":
            if i + 1 >= n or toks[i + 1] not in _TENS_REV:
                raise ValueError("expected a tens digit after 'mirongo'")
            val += 10 * _TENS_REV[toks[i + 1]]
            stage = 2
            i += 2
        elif t == "icumi":
            val += 10
            stage = 4
            i += 1
            # "icumi na bitanu" is also said for 15.
            if not multiplier and i < n and toks[i] in allowed:
                val += allowed[toks[i]]
                i += 1
        elif t == "cumi":
            if i + 1 < n and toks[i + 1] in allowed:
                val += 10 + allowed[toks[i + 1]]
                stage = 4
                i += 2
            else:
                # "cumi" alone is a common spoken form of "icumi" (10).
                val += 10
                stage = 4
                i += 1
    if stage in (0, 1, 2) and i < n and toks[i] in allowed:
        val += allowed[toks[i]]
        i += 1
    return val, i


def from_words(text: str) -> int:
    """Parse Kirundi number words back to an int.

    Accepts the output of :func:`to_words` for any noun class, in any case,
    with ``n'`` or ``na`` joins and typographic apostrophes.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    toks = _tokens(text)
    if not toks:
        raise ValueError("empty input")
    if toks in (["ubusa"], ["zeru"]):
        return 0
    if toks[0] == "haze":
        if len(toks) < 2 or toks[1] in ("haze", "ubusa", "zeru"):
            raise ValueError("haze must be followed by a number above zero")
        return -from_words(" ".join(toks[1:]))
    total = 0
    i = 0
    last = 10 ** 12
    n = len(toks)
    while i < n and toks[i] in _GROUP_NOUNS:
        size, allowed = _GROUP_NOUNS[toks[i]]
        i += 1
        if allowed is None:
            mult = 1
        else:
            mult, j = _chunk(toks, i, allowed, True)
            if j == i:
                raise ValueError("expected a number after %r" % toks[i - 1])
            i = j
        if size > last:
            raise ValueError("groups out of order")
        last = size
        total += size * mult
        # After plain hundreds a bare tens digit is a tens count:
        # "ibihumbi amajana abiri n'itatu" is 200,030.
        if (allowed is not None and mult % 100 == 0 and i < n
                and toks[i] in _TENS_REV and toks[i] != "indwi"):
            total += 10 * _TENS_REV[toks[i]]
            i += 1
        if i < n and toks[i] == ",":
            i += 1
    rest, j = _chunk(toks, i, _ALL_UNITS)
    total += rest
    i = j
    if i < n:
        raise ValueError("cannot parse %r" % toks[i])
    if i == 0:
        raise ValueError("cannot parse %r" % text)
    return total


def money_words(amount: int) -> str:
    """Spell an amount of francs: 1 -> "ifaranga rimwe", 2 -> "amafaranga abiri"."""
    if isinstance(amount, bool) or not isinstance(amount, int):
        raise TypeError("amount must be an int")
    if amount < 0:
        raise ValueError("amount must not be negative")
    if amount == 0:
        return "nta mafaranga"
    if amount == 1:
        return "ifaranga " + to_words(1, 5)
    return "amafaranga " + to_words(amount, 6)


_DECIMAL = re.compile(r"([0-9]+)\.([0-9]+)")

# Digits after the point that start with 0 and have exactly this many digits
# are counted in hundredths, thousandths or millionths.
_DENOMINATORS = {2: "ivyijana", 3: "ivyigihumbi", 6: "ivyumuliyoni",
                 9: "ivyamiliyaridi"}
_DENOMINATOR_LEN = {v: k for k, v in _DENOMINATORS.items()}
# Also read, not written.
_DENOMINATOR_LEN.update({"ivyamiliyare": 9, "ivyamiliyari": 9})


def _things(n: int) -> str:
    """A count of things: a final 1 is kimwe and a final 4 is bine. Plain
    counting (rimwe, kane) is for the number on its own."""
    if n == 1:
        return to_words(1, 7)
    if n > 1 and n % 10 in (1, 4):
        return to_words(n, 8)
    return to_words(n)


def _ibice(v: int) -> str:
    """A count of ibice (class 8); exactly one is kimwe (class 7)."""
    return to_words(v, 7 if v == 1 else 8)


def decimal_to_words(text: str) -> str:
    """Spell a decimal such as ``"45.4"``. A leading ``-`` gives ``haze``
    (minus): ``-6.5`` is ``haze gatandatu n'ibice bitanu``.

    Without a sign:

    * No zero right after the point: whole part, ``n'ibice``, then the digits
      after the point as one class 8 number. ``45.4`` is
      ``mirongo ine na gatanu n'ibice bine``.
    * Zeros right after the point, 2, 3, 6 or 9 digits in all: hundredths,
      thousandths, millionths, billionths. ``1.05`` is ``rimwe n'ivyijana bitanu``.
    * The whole part counts things: a final 1 is ``kimwe`` and a final 4 is
      ``bine``, so ``4.002`` starts ``bine n'ivyigihumbi``.
    * Zeros with any other number of digits: the zeros are read one by one
      as ``ubusa``. ``2.00004`` is ``kabiri n'ibice ubusa ubusa ubusa ubusa
      bine``.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    t = text.strip()
    if t[:1] in ("-", "\u2212"):
        return "haze " + _decimal_unsigned(t[1:])
    return _decimal_unsigned(t)


def _decimal_unsigned(text: str) -> str:
    m = _DECIMAL.fullmatch(text.strip())
    if not m:
        raise ValueError("expected digits, a point, then digits: %r" % text)
    head = to_words(int(m.group(1)))
    frac = m.group(2)
    zeros = len(frac) - len(frac.lstrip("0"))
    rest = frac[zeros:]
    if zeros == 0:
        return "%s n'ibice %s" % (head, _ibice(int(frac)))
    if not rest:
        return "%s n'ibice %s" % (head, " ".join(["ubusa"] * zeros))
    if len(frac) in _DENOMINATORS:
        return "%s n'%s %s" % (head, _DENOMINATORS[len(frac)],
                               _ibice(int(rest)))
    last = "rimwe" if int(rest) == 1 else _ibice(int(rest))
    return "%s n'ibice %s %s" % (head, " ".join(["ubusa"] * zeros), last)


def decimal_from_words(text: str) -> str:
    """Inverse of :func:`decimal_to_words`; returns a string like ``"45.4"``."""
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    toks = _tokens(text)
    negative = toks[:1] == ["haze"]
    if negative:
        toks = toks[1:]
    k = next((i for i, t in enumerate(toks)
              if t == "ibice" or t in _DENOMINATOR_LEN), -1)
    if k < 0:
        raise ValueError("expected n'ibice, n'ivyijana, n'ivyigihumbi or "
                         "n'ivyumuliyoni between the two parts: %r" % text)
    left, right = toks[:k], toks[k + 1:]
    if not left or not right:
        raise ValueError("a number is needed on both sides of %s" % toks[k])
    if toks[k] == "ibice":
        zeros = 0
        while zeros < len(right) and right[zeros] == "ubusa":
            zeros += 1
        rest = right[zeros:]
        if rest:
            frac = "0" * zeros + str(from_words(" ".join(rest)))
        else:
            frac = "0" * zeros
    else:
        size = _DENOMINATOR_LEN[toks[k]]
        v = from_words(" ".join(right))
        if not 1 <= v < 10 ** (size - 1):
            raise ValueError("%s takes a number from 1 to %d"
                             % (toks[k], 10 ** (size - 1) - 1))
        frac = str(v).zfill(size)
    return "%s%d.%s" % ("-" if negative else "", from_words(" ".join(left)),
                        frac)


_FRACTION = re.compile(r"([-\u2212]?)([0-9]+)/([0-9]+)")


def fraction_to_words(text: str) -> str:
    """Spell a fraction such as ``"13/454"``.

    The top is a class 8 count (``kimwe`` for one), then ``vya`` or ``vy'``
    before the bottom, which is a counting number. One half and one third
    are ``icakabiri`` and ``icagatatu``; one over any other number is
    ``kimwe ca ...`` or ``kimwe c'...``. A leading ``-`` gives ``haze``.

    ``"5/100"`` is ``bitanu vy'ijana`` and ``"-4/5"`` is
    ``haze bine vya gatanu``.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    m = _FRACTION.fullmatch(text.strip())
    if not m:
        raise ValueError("expected digits, a slash, then digits: %r" % text)
    top, bottom = int(m.group(2)), int(m.group(3))
    if bottom < 2:
        raise ValueError("the bottom of a fraction must be at least 2: %r"
                         % text)
    low = _things(bottom)
    if top == 1 and bottom in (2, 3):
        body = "ica" + low
    else:
        vowel = low[0] in _VOWELS
        if top == 1:
            link = "c'" if vowel else "ca "
        else:
            link = "vy'" if vowel else "vya "
        body = "%s %s%s" % (_ibice(top), link, low)
    return ("haze " if m.group(1) else "") + body


def fraction_from_words(text: str) -> str:
    """Inverse of :func:`fraction_to_words`; returns a string like ``"13/454"``.

    Also reads ``ica kabiri`` and ``kimwe ca kabiri`` for 1/2.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    toks = _tokens(text)
    negative = toks[:1] == ["haze"]
    if negative:
        toks = toks[1:]
    if not toks:
        raise ValueError("empty input")
    _unglue("ubusa")  # makes sure the word list exists
    first = toks[0]
    if first == "ica" and len(toks) > 1:
        left, right = ["kimwe"], toks[1:]
    elif first.startswith("ica") and first[3:] in _KNOWN:
        left, right = ["kimwe"], [first[3:]] + toks[1:]
    else:
        k = next((i for i, t in enumerate(toks)
                  if t in ("ca", "vya") or t.startswith(("c'", "vy'"))), -1)
        if k < 0:
            raise ValueError("expected ca, vya, c' or vy' between the two "
                             "parts: %r" % text)
        glued = toks[k].partition("'")[2]
        left = toks[:k]
        right = ([glued] if glued else []) + toks[k + 1:]
    if not left or not right:
        raise ValueError("a number is needed on both sides of the fraction")
    top = from_words(" ".join(left))
    bottom = from_words(" ".join(right))
    if bottom < 2:
        raise ValueError("the bottom of a fraction must be at least 2")
    return "%s%d/%d" % ("-" if negative else "", top, bottom)


def ordinal_to_words(n: int) -> str:
    """First, second, third...: ``1`` is ``ica mbere``, ``2`` is
    ``ica kabiri``, ``3`` is ``ica gatatu``, then ``ica`` plus the counting
    number."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an int")
    if n < 1:
        raise ValueError("an ordinal starts at 1: %r" % n)
    if n == 1:
        return "ica mbere"
    body = "cumi" if n == 10 else to_words(n)
    return ("ic'" if body[0] in _VOWELS else "ica ") + body


def ordinal_from_words(text: str) -> int:
    """Inverse of :func:`ordinal_to_words`. Also reads the glued spelling
    (``icambere``, ``icakabiri``)."""
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    toks = _tokens(text)
    if not toks:
        raise ValueError("empty input")
    _unglue("ubusa")  # makes sure the word list exists
    first = toks[0]
    if first.startswith("ic'") and len(first) > 3:
        toks = ["ica", first[3:]] + toks[1:]
    elif first != "ica" and first.startswith("ica") and (
            first[3:] == "mbere" or first[3:] in _KNOWN):
        toks = ["ica", first[3:]] + toks[1:]
    if toks[0] != "ica" or len(toks) < 2:
        raise ValueError("an ordinal starts with ica: %r" % text)
    rest = toks[1:]
    if rest == ["mbere"]:
        return 1
    v = from_words(" ".join(rest))
    if v < 2:
        raise ValueError("ica mbere is the first: %r" % text)
    return v
