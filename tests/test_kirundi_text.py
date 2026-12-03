import contextlib
import datetime
import io
import json
import os
import random
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import kirundi_text as kt  # noqa: E402
from kirundi_text import cli  # noqa: E402

with open(os.path.join(ROOT, "tests", "vectors.json"), encoding="utf-8") as fh:
    V = json.load(fh)


class Vectors(unittest.TestCase):
    def test_to_words(self):
        for c in V["toWords"]:
            self.assertEqual(kt.to_words(c["n"], c["cls"]), c["words"], c)

    def test_to_words_errors(self):
        for c in V["toWordsErrors"]:
            with self.assertRaises(ValueError, msg=c):
                kt.to_words(c["n"], c["cls"])

    def test_from_words(self):
        for c in V["fromWords"]:
            self.assertEqual(kt.from_words(c["words"]), c["n"], c)

    def test_from_words_errors(self):
        for w in V["fromWordsErrors"]:
            with self.assertRaises(ValueError, msg=w):
                kt.from_words(w)

    def test_decimals(self):
        for c in V["decimals"]:
            self.assertEqual(kt.decimal_to_words(c["in"]), c["words"])
            self.assertEqual(kt.decimal_from_words(c["words"]), c["in"])
        for c in V["decimalVariants"]:
            self.assertEqual(kt.decimal_from_words(c["words"]), c["out"])
        for bad in V["decimalErrors"]:
            with self.assertRaises(ValueError):
                kt.decimal_to_words(bad)

    def test_hundreds_then_remainder_round_trip(self):
        for h in range(1, 10):
            for rem in range(1, 100):
                for cls in (None, 4, 8):
                    n = h * 100000 + rem
                    try:
                        w = kt.to_words(n, cls)
                    except ValueError:
                        continue
                    self.assertEqual(kt.from_words(w), n, (n, cls, w))

    def test_ordinals(self):
        for c in V["ordinals"]:
            self.assertEqual(kt.ordinal_to_words(c["in"]), c["words"])
            self.assertEqual(kt.ordinal_from_words(c["words"]), c["in"])
        for c in V["ordinalVariants"]:
            self.assertEqual(kt.ordinal_from_words(c["words"]), c["out"])
        for bad in V["ordinalErrors"]:
            with self.assertRaises(ValueError):
                kt.ordinal_from_words(bad)
        with self.assertRaises(ValueError):
            kt.ordinal_to_words(0)
        with self.assertRaises(TypeError):
            kt.ordinal_to_words("1")

    def test_fractions(self):
        for c in V["fractions"]:
            self.assertEqual(kt.fraction_to_words(c["in"]), c["words"])
            self.assertEqual(kt.fraction_from_words(c["words"]), c["in"])
        for c in V["fractionVariants"]:
            self.assertEqual(kt.fraction_from_words(c["words"]), c["out"])
        for bad in V["fractionErrors"]:
            with self.assertRaises(ValueError):
                kt.fraction_to_words(bad)

    def test_date_patterns(self):
        for c in V["datePatterns"]:
            self.assertEqual(kt.format_date(tuple(c["ymd"]), c["pattern"]), c["out"])
        for bad in V["datePatternErrors"]:
            with self.assertRaises(ValueError):
                kt.format_date((2026, 12, 3), bad)
        self.assertEqual(kt.date_parts((2026, 12, 3))["Weekday"], "Kuwa kane")

    def test_money(self):
        for c in V["money"]:
            self.assertEqual(kt.money_words(c["amount"]), c["words"])

    def test_dates(self):
        for c in V["dates"]:
            y, m, d = c["ymd"]
            self.assertEqual(kt.weekday(y, m, d), c["weekday"])
            self.assertEqual(kt.format_date((y, m, d), "long"), c["long"])
            self.assertEqual(kt.format_date((y, m, d), "short"), c["short"])
            self.assertEqual(kt.format_date(datetime.date(y, m, d)), c["long"])

    def test_date_errors(self):
        for y, m, d in V["dateErrors"]:
            with self.assertRaises(ValueError):
                kt.format_date((y, m, d))

    def test_months(self):
        for c in V["months"]:
            self.assertEqual(kt.month_name(c["month"]), c["name"])
            self.assertEqual(kt.parse_month(c["name"]), c["month"])
        for c in V["monthParse"]:
            self.assertEqual(kt.parse_month(c["name"]), c["month"])
        for name in V["monthParseErrors"]:
            with self.assertRaises(ValueError):
                kt.parse_month(name)

    def test_text(self):
        for c in V["normalize"]:
            self.assertEqual(kt.normalize(c["in"]), c["out"])
        for c in V["fold"]:
            self.assertEqual(kt.fold(c["in"]), c["out"])
        for c in V["tokens"]:
            self.assertEqual(kt.tokens(c["in"]), c["out"])
        for c in V["expand"]:
            self.assertEqual(kt.expand_numbers(c["in"]), c["out"])


class Properties(unittest.TestCase):
    def test_round_trip_low(self):
        for n in range(0, 30000):
            self.assertEqual(kt.from_words(kt.to_words(n)), n)

    def test_round_trip_random_all_classes(self):
        rnd = random.Random(7)
        for _ in range(5000):
            n = rnd.randrange(2, 10 ** rnd.randrange(1, 13))
            for cls in (None,) + kt.PLURAL_CLASSES:
                self.assertEqual(kt.from_words(kt.to_words(n, cls)), n, (n, cls))

    def test_round_trip_boundaries(self):
        for q in range(2, 200):
            for rem in (1, 2, 8, 9, 10, 11, 18, 19, 20, 21, 100, 108):
                for base in (1000, 10 ** 6, 10 ** 9):
                    n = q * base + rem
                    for cls in (None, 8, 2):
                        self.assertEqual(kt.from_words(kt.to_words(n, cls)), n)

    def test_unique_words(self):
        seen = {}
        for n in range(0, 30000):
            w = kt.to_words(n)
            self.assertNotIn(w, seen, (n, seen.get(w)))
            seen[w] = n

    def test_class_messages(self):
        with self.assertRaisesRegex(ValueError, "plural class; use one of 1, 3"):
            kt.to_words(1, 2)
        with self.assertRaisesRegex(ValueError, "singular class; use one of 2, 4"):
            kt.to_words(3, 7)
        with self.assertRaisesRegex(ValueError, "not a valid class"):
            kt.to_words(3, 99)

    def test_max_value(self):
        self.assertEqual(kt.from_words(kt.to_words(kt.MAX_VALUE)), kt.MAX_VALUE)

    def test_types(self):
        for bad in (1.5, "1", None, True):
            with self.assertRaises(TypeError):
                kt.to_words(bad)
        with self.assertRaises(TypeError):
            kt.from_words(5)

    def test_weekday_matches_datetime(self):
        d = datetime.date(1900, 1, 1)
        while d < datetime.date(2101, 1, 1):
            self.assertEqual(kt.weekday(d.year, d.month, d.day), d.weekday())
            d += datetime.timedelta(days=37)

    def test_weekdays_cycle(self):
        names = [kt.weekday_name(2026, 11, day) for day in range(23, 30)]
        self.assertEqual(names, [w for w in kt.WEEKDAYS])

    def test_fold_idempotent(self):
        for s in ("Éducation", "N\u2019AMAJANA", "Ikirundi"):
            self.assertEqual(kt.fold(kt.fold(s)), kt.fold(s))


class Cli(unittest.TestCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = cli.main(list(argv))
            except SystemExit as exc:
                code = exc.code
        return code, out.getvalue().strip(), err.getvalue().strip()

    def test_num(self):
        self.assertEqual(self.run_cli("num", "1500"),
                         (0, "igihumbi n'amajana atanu", ""))
        self.assertEqual(self.run_cli("num", "3", "--class", "2")[1], "batatu")

    def test_words(self):
        self.assertEqual(self.run_cli("words", "mirongo ibiri", "na", "rimwe")[1], "21")

    def test_typed_dates(self):
        from kirundi_text.cli import _typed_date
        self.assertEqual(_typed_date("2026-12-03"), (2026, 12, 3))
        self.assertEqual(_typed_date("3/12/2026"), (2026, 12, 3))
        self.assertEqual(_typed_date("Kuwa kane, 3 Kigarama 2026"), "2026-12-03")
        self.assertEqual(_typed_date("3 kigarama 2026"), "2026-12-03")
        self.assertEqual(_typed_date("Itariki 3 Kigarama 2024"), "2024-12-03")
        self.assertEqual(self.run_cli("date", "2024-12-03", "--itariki")[1],
                         "Itariki 3 Kigarama 2024")
        self.assertIsNone(_typed_date("12"))
        with self.assertRaises(ValueError):
            _typed_date("30 Ruhuhuma 2026")

    def test_negative(self):
        self.assertEqual(self.run_cli("num", "-6")[1], "haze gatandatu")
        self.assertEqual(self.run_cli("words", "haze", "gatandatu")[1], "-6")
        self.assertEqual(self.run_cli("num", "-6.5")[1],
                         "haze gatandatu n'ibice bitanu")
        self.assertEqual(self.run_cli("money", "-1")[0], 1)

    def test_errors(self):
        code, out, err = self.run_cli("num", "1000000000000")
        self.assertEqual(code, 1)
        self.assertTrue(err.startswith("error:"))
        self.assertEqual(self.run_cli("num", "abc")[0], 1)
        self.assertEqual(self.run_cli()[0], 2)

    def test_date_and_month(self):
        self.assertEqual(self.run_cli("date", "2026-12-03")[1],
                         "Kuwa kane, 3 Kigarama 2026")
        self.assertEqual(self.run_cli("date", "2026-12-03", "--short")[1],
                         "3 Kigarama 2026")
        self.assertEqual(self.run_cli("date", "2026-02-30")[0], 1)
        self.assertEqual(self.run_cli("date", "nope")[0], 1)
        self.assertEqual(self.run_cli("month", "12")[1], "Kigarama")
        self.assertEqual(self.run_cli("month", "Kigarama")[1], "12")

    def test_text_commands(self):
        self.assertEqual(self.run_cli("money", "1")[1], "ifaranga rimwe")
        self.assertEqual(self.run_cli("expand", "Nafashe", "3", "abantu")[1],
                         "Nafashe gatatu abantu")
        self.assertEqual(self.run_cli("tokens", "n'amajana")[1], "n'\namajana")
        self.assertEqual(self.run_cli("fold", "Éducation")[1], "education")
        self.assertEqual(self.run_cli("norm", "a\u00a0 b")[1], "a b")


if __name__ == "__main__":
    unittest.main()
