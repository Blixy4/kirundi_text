#!/usr/bin/env python3
"""Write the shared test vectors used by the Python, JS and Dart tests.

The GOLDEN tables below are written by hand. The generator refuses to write
anything if the Python reference disagrees with them, so a regression in the
reference cannot silently become the new expected output. The sweep cases are
generated from the Python reference and exist to keep JS and Dart identical.

Run from the repository root:  python tools/gen_vectors.py
"""

import json
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from kirundi_text import (  # noqa: E402
    decimal_from_words, decimal_to_words, expand_numbers, fold,
    fraction_from_words, fraction_to_words, format_date, ordinal_from_words, ordinal_to_words, from_words, money_words, month_name,
    normalize, parse_month, to_words, tokens, weekday,
)

# Forms marked "native" were given by a fluent speaker: 20 is "mirongo ibiri",
# 20,009 differs from 29,000, and 218,000 repeats "ibihumbi" unlike 200,018.
GOLDEN_NUMBERS = [
    (29000, None, "ibihumbi mirongo ibiri n'icenda"),  # native
    (200018, None, "ibihumbi amajana abiri na cumi n'umunani"),  # native
    (218000, None, "ibihumbi amajana abiri n'ibihumbi cumi n'umunani"),  # native
    (0, None, "ubusa"), (1, None, "rimwe"), (2, None, "kabiri"),
    (3, None, "gatatu"), (4, None, "kane"), (5, None, "gatanu"),
    (6, None, "gatandatu"), (7, None, "indwi"), (8, None, "umunani"),
    (9, None, "icenda"), (10, None, "icumi"),
    (11, None, "cumi na rimwe"), (12, None, "cumi na kabiri"),
    (17, None, "cumi n'indwi"), (18, None, "cumi n'umunani"),
    (19, None, "cumi n'icenda"), (20, None, "mirongo ibiri"),
    (21, None, "mirongo ibiri na rimwe"), (29, None, "mirongo ibiri n'icenda"),
    (30, None, "mirongo itatu"), (40, None, "mirongo ine"),
    (50, None, "mirongo itanu"), (60, None, "mirongo itandatu"),
    (70, None, "mirongo indwi"), (80, None, "mirongo inani"),
    (90, None, "mirongo icenda"), (99, None, "mirongo icenda n'icenda"),
    (100, None, "ijana"), (101, None, "ijana na rimwe"),
    (110, None, "ijana n'icumi"), (111, None, "ijana na cumi na rimwe"),
    (120, None, "ijana na mirongo ibiri"), (200, None, "amajana abiri"),
    (250, None, "amajana abiri na mirongo itanu"),
    (999, None, "amajana icenda na mirongo icenda n'icenda"),
    (1000, None, "igihumbi"), (1001, None, "igihumbi na rimwe"),
    (1500, None, "igihumbi n'amajana atanu"),
    (2000, None, "ibihumbi bibiri"),
    (2026, None, "ibihumbi bibiri na mirongo ibiri na gatandatu"),
    (10000, None, "ibihumbi icumi"), (15000, None, "ibihumbi cumi na bitanu"),
    (20009, None, "ibihumbi mirongo ibiri na cenda"),
    (100000, None, "ibihumbi ijana"),
    (1000000, None, "miliyoni imwe"),
    (2500000, None, "miliyoni zibiri n'ibihumbi amajana atanu"),
    (1000000000, None, "miliyari imwe"),
    (1, 1, "umwe"), (1, 5, "rimwe"), (1, 7, "kimwe"), (1, 9, "imwe"),
    (2, 2, "babiri"), (3, 8, "bitatu"), (5, 10, "zitanu"),
    (999999999999, None, "miliyari amajana icenda na mirongo icenda n'icenda na miliyoni amajana icenda na mirongo icenda n'icenda n'ibihumbi amajana icenda na mirongo icenda n'icenda n'amajana icenda na mirongo icenda n'icenda"),  # native: a group of 3 digits is read once
    (999000, None, "ibihumbi amajana icenda na mirongo icenda n'icenda"),
    (230000, None, "ibihumbi amajana abiri na mirongo itatu"),
    (225000, None, "ibihumbi amajana abiri na mirongo ibiri na bitanu"),  # native
    (220005, None, "ibihumbi amajana abiri na mirongo ibiri na gatanu"),  # native
    (545000, None, "ibihumbi amajana atanu na mirongo ine na bitanu"),  # native
    (540005, None, "ibihumbi amajana atanu na mirongo ine na gatanu"),  # native
    (200030, None, "ibihumbi amajana abiri n'itatu"),  # native: mirongo is dropped
    (900099, None, "ibihumbi amajana cenda n'icenda n'icenda"),  # native
    (200025, None, "ibihumbi amajana abiri n'ibiri na gatanu"),
    (200070, None, "ibihumbi amajana abiri n'irindwi"),
    (200007, None, "ibihumbi amajana abiri n'indwi"),
    (200009, None, "ibihumbi amajana abiri na cenda"),
    (200008, None, "ibihumbi amajana abiri n'umunani"),
    (800030, None, "ibihumbi amajana umunani n'itatu"),
    (800080, None, "ibihumbi amajana umunani n'inani"),
    (200000030, None, "miliyoni amajana abiri n'itatu"),
    (200003, 4, "ibihumbi amajana abiri, n'itatu"),
    (220009, None, "ibihumbi amajana abiri na mirongo ibiri na cenda"),
    (-6, None, "haze gatandatu"),  # native
    (-1, None, "haze rimwe"), (-21, 2, "haze mirongo ibiri n'umwe"),
    (700, None, "amajana indwi"),  # native: hundreds take plain "indwi"
    (7, 2, "barindwi"), (7, 4, "indwi"), (7, 6, "indwi"), (7, 8, "birindwi"), (8, 2, "umunani"), (21, 2, "mirongo ibiri n'umwe"),
    (21, 8, "mirongo ibiri na kimwe"), (12, 2, "cumi na babiri"),
]

GOLDEN_MONEY = [
    (0, "nta mafaranga"), (1, "ifaranga rimwe"), (2, "amafaranga abiri"),
    (21, "amafaranga mirongo ibiri na rimwe"),
    (1500, "amafaranga igihumbi n'amajana atanu"),
]

GOLDEN_DECIMALS = [
    ("45.4", "mirongo ine na gatanu n'ibice bine"),
    ("2.1101", "kabiri n'ibice igihumbi n'ijana na kimwe"),
    ("0.111", "ubusa n'ibice ijana na cumi na kimwe"),
    ("3.5", "gatatu n'ibice bitanu"),
    ("45.0", "mirongo ine na gatanu n'ibice ubusa"),
    ("1.05", "rimwe n'ivyijana bitanu"),  # native: hundredths
    ("4.002", "kane n'ivyigihumbi bibiri"),  # native: thousandths
    ("3.000004", "gatatu n'ivyumuliyoni bine"),  # native: millionths
    ("5.0001", "gatanu n'ibice ubusa ubusa ubusa rimwe"),  # native: literal zeros
    ("2.00004", "kabiri n'ibice ubusa ubusa ubusa ubusa bine"),  # native: literal zeros
    ("4.025", "kane n'ivyigihumbi mirongo ibiri na bitanu"),
    ("1.00", "rimwe n'ibice ubusa ubusa"),
    ("14.5", "cumi na kane n'ibice bitanu"),
    ("1.000000005", "rimwe n'ivyamiliyaridi bitanu"),  # native
    ("0.1", "ubusa n'ibice kimwe"),
    ("-6.5", "haze gatandatu n'ibice bitanu"),  # native
    ("-0.05", "haze ubusa n'ivyijana bitanu"),
    ("2.001", "kabiri n'ivyigihumbi kimwe"),
    ("7.0000004", "indwi n'ibice ubusa ubusa ubusa ubusa ubusa ubusa bine"),
]
GOLDEN_FRACTIONS = [
    ("1/2", "icakabiri"),  # native
    ("1/3", "icagatatu"),  # native
    ("1/7", "kimwe c'indwi"),  # native
    ("5/100", "bitanu vy'ijana"),  # native
    ("13/454", "cumi na bitatu vy'amajana ane na mirongo itanu na bine"),  # native
    ("-4/5", "haze bine vya gatanu"),  # native
    ("-1/2", "haze icakabiri"),  # native
    ("2/3", "bibiri vya gatatu"),
    ("1/4", "kimwe ca bine"),
    ("3/21", "bitatu vya mirongo ibiri na kimwe"),
    ("1/10", "kimwe c'icumi"),
    ("7/2", "birindwi vya kabiri"),
]
FRACTION_VARIANTS = [
    ("ica kabiri", "1/2"), ("kimwe ca kabiri", "1/2"),
    ("haze kimwe ca kabiri", "-1/2"), ("Haze KIMWE c\u2019indwi", "-1/7"),
    ("bine vyagatanu", None),
]
FRACTION_ERRORS = ["1/1", "1/0", "5", "1/", "/2", "a/b", "1.5/2", "-1/-2", ""]
GOLDEN_ORDINALS = [
    (1, "ica mbere"), (2, "ica kabiri"), (3, "ica gatatu"), (4, "ica kane"),
    (5, "ica gatanu"), (10, "ica cumi"), (20, "ica mirongo ibiri"),
    (7, "ic'indwi"), (9, "ic'icenda"), (11, "ica cumi na rimwe"),
    (40, "ica mirongo ine"), (100, "ic'ijana"), (200, "ic'amajana abiri"),
    (1000, "ic'igihumbi"),
]
ORDINAL_VARIANTS = [
    ("Ica Mbere", 1), ("icambere", 1), ("icakabiri", 2), ("ica kabiri", 2),
    ("ICA GATATU", 3), ("ica ijana", 100), ("ic\u2019ijana", 100), ("IC'INDWI", 7),
]
ORDINAL_ERRORS = ["ica", "mbere", "kabiri", "ica rimwe", "ica ubusa", "", "ica mbere mbere"]
DECIMAL_VARIANTS = [
    ("MIRONGO INE na gatanu N\u2019IBICE bine", "45.4"),
    ("kabiri na ibice bibiri", "2.2"),
    ("kimwe n'ivyijana bitanu", "1.05"),
    ("cumi n'ibice bitandatu", "10.6"),
    ("cumi nibice bitandatu", "10.6"),
    ("kimwe nivyijana bitanu", "1.05"),
    ("rimwe n'ivyamiliyari bitanu", "1.000000005"),
    ("rimwe n'ivyamiliyare bitanu", "1.000000005"),
    ("kane n'ivyigihumbi bibiri", "4.002"),
]
DECIMAL_ERRORS = ["45", "45.", ".5", "--1.5", "-.5", "-45", "haze 1.5", "a.b", "1.2.3", ""]

GOLDEN_DATES = [
    ((2026, 12, 3), "long", "Kuwa kane, 3 Kigarama 2026"),
    ((2026, 12, 3), "short", "3 Kigarama 2026"),
    ((2024, 2, 29), "long", "Kuwa kane, 29 Ruhuhuma 2024"),
    ((2026, 1, 1), "long", "Kuwa kane, 1 Nzero 2026"),
    ((2026, 12, 6), "long", "Ku wamungu, 6 Kigarama 2026"),
    ((2026, 7, 1), "short", "1 Mukakaro 2026"),
    ((2024, 12, 3), "itariki", "Itariki 3 Kigarama 2024"),  # native
    ((2026, 12, 3), "itariki", "Itariki 3 Kigarama 2026"),
    ((2026, 12, 3), "{Weekday}, itariki {day} {month} {year}", "Kuwa kane, itariki 3 Kigarama 2026"),
    ((2026, 12, 3), "{year}-{month_number}-{day}", "2026-12-3"),
]

NUMBER_ERRORS = [
    (-(10 ** 12), None), (10 ** 12, None), (1, 2), (2, 1), (5, 5), (3, 15),
]
WORD_ERRORS = [
    "", "   ", "abantu", "amajana", "mirongo",
    "haze", "haze ubusa", "haze haze rimwe", "ibihumbi", "rimwe kabiri", "icumi icumi", "igihumbi miliyoni",
]

NORMALIZE_CASES = [
    "n\u2019amajana  abiri", "  Ikirundi\u00a0kirekire ", "bu\u200bnga",
    "y`abantu", "IKIRUNDI", "café", "",
]
FOLD_CASES = [
    "Ikirundi", "Éducation", "N\u2019AMAJANA Abiri", "  Français  ",
    "Kigarama", "à l\u2019école",
]
TOKEN_CASES = [
    "n'amajana abiri", "N\u2019amajana abiri, na gatatu!", "y'abantu b'i Burundi",
    "", "  ", "ibihumbi 15", "ikaramu-yanje", "a'b'c",
]
EXPAND_CASES = [
    "Nafashe 3 abantu", "ID 2026", "0", "a1b22c333", "no digits",
    "123456789012", "99999999999", "0000000000001", "1000000000000",
    "00000000000000", "007",
]
FROM_WORDS_VARIANTS = [
    ("ibihumbi amajana abiri, na mirongo itatu", 200030),
    ("ibihumbi amajana icenda, na mirongo icenda n'icenda", 900099),
    ("ibihumbi amajana icenda n'icenda n'icenda", 900099),
    ("ibihumbi amajana abiri nitatu", 200030),
    ("MIRONGO IBIRI NA RIMWE", 21), ("mirongo ibiri n\u2019icenda", 29),
    ("mirongo ibiri na icenda", 29), ("  igihumbi   n'amajana atanu ", 1500),
    ("ubusa", 0), ("cumi", 10), ("ibihumbi cumi", 10000), ("cumi na rimwe", 11),
    ("cumi nabitanu", 15), ("icumi na bitanu", 15), ("icumi nabitanu", 15), ("icumi na kabiri", 12), ("mirongo ibiri nicenda", 29), ("amajana abiri namirongo itatu", 230),
    ("Ibihumbi Mirongo ibiri NAkimwe", 21000), ("zeru", 0), ("mirongo irindwi", 70),
    ("ibihumbi mirongo irindwi", 70000), ("mirongo irindwi na rimwe", 71),
]


def main():
    for n, cls, want in GOLDEN_NUMBERS:
        got = to_words(n, cls)
        assert got == want, (n, cls, got, want)
        assert from_words(got) == n, (got, n)
    for n, want in GOLDEN_MONEY:
        assert money_words(n) == want, (n, money_words(n), want)
    for text, want in GOLDEN_DECIMALS:
        assert decimal_to_words(text) == want, (text, decimal_to_words(text), want)
        assert decimal_from_words(want) == text, (want, text)
    rd = random.Random(7)
    for _ in range(3000):
        text = "%d.%s" % (rd.choice([0, 1, 5, 45, 1234]), "".join(
            rd.choice("0001234567") for _ in range(rd.randint(1, 9))))
        assert decimal_from_words(decimal_to_words(text)) == text, text
    for n, want in GOLDEN_ORDINALS:
        assert ordinal_to_words(n) == want, (n, ordinal_to_words(n), want)
        assert ordinal_from_words(want) == n, (want, n)
    for text, want in ORDINAL_VARIANTS:
        assert ordinal_from_words(text) == want, (text, want)
    for n in range(1, 2001):
        assert ordinal_from_words(ordinal_to_words(n)) == n, n
    for text, want in GOLDEN_FRACTIONS:
        assert fraction_to_words(text) == want, (text, fraction_to_words(text), want)
        assert fraction_from_words(want) == text, (want, text)
    for text, want in FRACTION_VARIANTS:
        if want is None:
            continue
        assert fraction_from_words(text) == want, (text, want)
    for text, want in DECIMAL_VARIANTS:
        assert decimal_from_words(text) == want, (text, want)
    for ymd, style, want in GOLDEN_DATES:
        assert format_date(ymd, style) == want, (ymd, style, format_date(ymd, style))
    for text, want in FROM_WORDS_VARIANTS:
        assert from_words(text) == want, (text, from_words(text), want)

    rnd = random.Random(20261203)
    numbers = []

    def add(n, cls=None):
        if cls is not None and ((n == 1) != (cls in (1, 3, 5, 7, 9, 11, 12, 14, 15))):
            return
        if cls is not None and n >= 2 and cls not in (2, 4, 6, 8, 10, 13):
            return
        numbers.append({"n": n, "cls": cls, "words": to_words(n, cls)})

    for n in range(0, 401):
        add(n)
    # Hundreds of thousands followed by 1 to 99: the boundary where words
    # could be read two ways.
    for h in (1, 2, 5, 9):
        for rem in range(1, 100):
            for cls in (None, 4, 8):
                add(h * 100000 + rem, cls)
    for n in (1000, 1001, 1010, 1100, 1999, 2000, 9999, 10000, 20001, 20008,
              20009, 28000, 29000, 99999, 100000, 100001, 100008, 100010,
              100021, 108000, 110000, 120001, 200018, 218000, 999999, 1000000,
              1000001, 20000009, 20000000, 21000000, 1000000000, 20000000009,
              999999999999):
        add(n)
        for cls in (2, 8, 6, 10):
            add(n, cls)
    for _ in range(300):
        n = rnd.randrange(401, 10 ** rnd.randrange(3, 13))
        add(n)
        add(n, rnd.choice((2, 4, 6, 8, 10, 13)))
    for cls in (1, 3, 5, 7, 9, 11, 12, 14, 15):
        add(1, cls)
    for n in range(2, 40):
        for cls in (2, 4, 6, 8, 10, 13):
            add(n, cls)

    from_words_cases = [{"words": c["words"], "n": c["n"]} for c in numbers]
    from_words_cases += [{"words": w, "n": n} for w, n in FROM_WORDS_VARIANTS]

    errors_to = [{"n": n, "cls": c} for n, c in NUMBER_ERRORS]
    for w in WORD_ERRORS:
        try:
            from_words(w)
        except ValueError:
            continue
        raise SystemExit("expected an error for %r" % (w,))

    money = [{"amount": n, "words": money_words(n)}
             for n in (0, 1, 2, 3, 8, 9, 10, 11, 21, 100, 101, 1500, 20009,
                       1000000)]

    dates = []
    for y, m, d in ((2026, 12, 3), (2024, 2, 29), (2026, 1, 1), (2026, 12, 6),
                    (2000, 2, 29), (1999, 12, 31), (2100, 3, 1), (2026, 7, 14),
                    (1, 1, 1), (2026, 2, 28)):
        dates.append({"ymd": [y, m, d], "weekday": weekday(y, m, d),
                      "long": format_date((y, m, d), "long"),
                      "short": format_date((y, m, d), "short")})
    date_errors = [[2026, 2, 29], [2026, 13, 1], [2026, 0, 1], [2026, 4, 31],
                   [0, 1, 1]]
    months = [{"month": m, "name": month_name(m)} for m in range(1, 13)]
    month_parse = [{"name": n, "month": parse_month(n)}
                   for n in ("nzero", "KIGARAMA", " Ruhuhuma ", "Myandagaro")]

    out = {
        "version": 1,
        "toWords": numbers,
        "toWordsErrors": errors_to,
        "fromWords": from_words_cases,
        "fromWordsErrors": WORD_ERRORS,
        "decimals": [{"in": a, "words": b} for a, b in GOLDEN_DECIMALS],
        "decimalVariants": [{"words": a, "out": b} for a, b in DECIMAL_VARIANTS],
        "decimalErrors": DECIMAL_ERRORS,
        "fractions": [{"in": a, "words": b} for a, b in GOLDEN_FRACTIONS],
        "fractionVariants": [{"words": a, "out": b} for a, b in FRACTION_VARIANTS if b],
        "fractionErrors": FRACTION_ERRORS,
        "ordinals": [{"in": a, "words": b} for a, b in GOLDEN_ORDINALS],
        "ordinalVariants": [{"words": a, "out": b} for a, b in ORDINAL_VARIANTS],
        "ordinalErrors": ORDINAL_ERRORS,
        "money": money,
        "dates": dates,
        "dateErrors": date_errors,
        "datePatterns": [
            {"ymd": [2026, 12, 3], "pattern": p, "out": format_date((2026, 12, 3), p)}
            for p in ("{Weekday}, itariki {day} {month} {year}",
                      "{year}-{month_number}-{day}", "{day}/{month_number}/{year}",
                      "{month} {day}, {year}", "{weekday} - {day}", "{year}")],
        "datePatternErrors": ["{foo}", "{day} {Month}"],
        "months": months,
        "monthParse": month_parse,
        "monthParseErrors": ["", "january", "13"],
        "normalize": [{"in": s, "out": normalize(s)} for s in NORMALIZE_CASES],
        "fold": [{"in": s, "out": fold(s)} for s in FOLD_CASES],
        "tokens": [{"in": s, "out": tokens(s)} for s in TOKEN_CASES],
        "expand": [{"in": s, "out": expand_numbers(s)} for s in EXPAND_CASES],
    }
    text = json.dumps(out, ensure_ascii=False, indent=1, sort_keys=True) + "\n"
    for rel in ("tests/vectors.json", "js/test/vectors.json",
                "dart/test/vectors.json"):
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    print("wrote %d number cases, %d bytes, to 3 files" % (len(numbers), len(text)))


if __name__ == "__main__":
    main()
