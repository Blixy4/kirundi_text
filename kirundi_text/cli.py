"""Command line: ``kirundi-text`` (also ``python -m kirundi_text``).

Exit codes: 0 success, 1 invalid value, 2 usage error.
"""

import argparse
import datetime
import re
import sys
from typing import List, Optional

from . import (
    __version__, decimal_from_words, decimal_to_words, expand_numbers,
    fraction_from_words, fraction_to_words, fold, format_date, from_words, money_words,
    ordinal_from_words, ordinal_to_words,
    month_name, normalize, parse_month, to_words, tokens,
)


def _build() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="kirundi-text",
        description="Numbers, dates and text tools for Kirundi.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", metavar="command")

    s = sub.add_parser("num", help="digits to words: kirundi-text num 1250")
    s.add_argument("number", help="whole number, decimal like 45.4, or fraction like 1/2")
    s.add_argument("--class", dest="cls", type=int, metavar="N",
                   help="noun class (1-15) for agreement")

    sub.add_parser("interactive",
                   help="type numbers, get words (and words, get numbers)")

    s = sub.add_parser("words", help="words to digits")
    s.add_argument("text", nargs="+")

    s = sub.add_parser("ordinal", help="first, second...: kirundi-text ordinal 3")
    s.add_argument("value", nargs="+", help="a number, or words like: ica kabiri")

    s = sub.add_parser("money", help="amount of francs in words")
    s.add_argument("amount", type=int)

    s = sub.add_parser("date", help="format a date (YYYY-MM-DD, default today)")
    s.add_argument("iso", nargs="?")
    s.add_argument("--short", action="store_true", help="omit the weekday")
    s.add_argument("--itariki", action="store_true",
                   help="write it as: Itariki 3 Kigarama 2026")

    s = sub.add_parser("month", help="month name from number, or number from name")
    s.add_argument("value")

    for name, helptext in (("norm", "normalize text"),
                           ("fold", "search key for text"),
                           ("tokens", "split text into tokens"),
                           ("expand", "replace digits in text with words")):
        s = sub.add_parser(name, help=helptext)
        s.add_argument("text", nargs="+")
    # Let negative fractions such as -4/5 be read as values, not options.
    for parser in [p] + list(sub.choices.values()):
        parser._negative_number_matcher = re.compile(
            r"^-[0-9]+(/[0-9]+)?$|^-[0-9]*\.[0-9]+$")
    return p


def _run(args: argparse.Namespace) -> str:
    if args.cmd == "num":
        if "/" in args.number:
            if args.cls is not None:
                raise ValueError("--class does not apply to fractions")
            return fraction_to_words(args.number)
        if "." in args.number:
            if args.cls is not None:
                raise ValueError("--class does not apply to decimals")
            return decimal_to_words(args.number)
        if not re.fullmatch(r"-?[0-9]+", args.number):
            raise ValueError("expected a whole number or a decimal like 45.4")
        return to_words(int(args.number), args.cls)
    if args.cmd == "words":
        text = " ".join(args.text)
        if "ibice" in text.lower():
            return decimal_from_words(text)
        try:
            return str(from_words(text))
        except ValueError:
            try:
                return fraction_from_words(text)
            except ValueError:
                pass
            raise
    if args.cmd == "ordinal":
        text = " ".join(args.value)
        if re.fullmatch(r"[0-9]+", text):
            return ordinal_to_words(int(text))
        return str(ordinal_from_words(text))
    if args.cmd == "money":
        return money_words(args.amount)
    if args.cmd == "date":
        if args.iso:
            try:
                y, m, d = (int(x) for x in args.iso.split("-"))
            except ValueError:
                raise ValueError("date must look like 2026-12-03")
            value = (y, m, d)
        else:
            value = datetime.date.today()
        style = "itariki" if args.itariki else "short" if args.short else "long"
        return format_date(value, style)
    if args.cmd == "month":
        if args.value.isdigit():
            return month_name(int(args.value))
        return str(parse_month(args.value))
    text = " ".join(args.text)
    if args.cmd == "norm":
        return normalize(text)
    if args.cmd == "fold":
        return fold(text)
    if args.cmd == "tokens":
        return "\n".join(tokens(text))
    return expand_numbers(text)


def _typed_date(line: str):
    """A date typed in interactive mode.

    2026-12-03, 3/12/2026, 3-12-2026 and "today" give a (y, m, d) tuple.
    A Kirundi date such as "Kuwa kane, 3 Kigarama 2026" or
    "3 Kigarama 2026" gives the ISO text, for example "2026-12-03".
    Anything else gives None.
    """
    t = re.sub(r"^itariki\s+(ya\s+)?", "", line.strip(), flags=re.IGNORECASE)
    if t.lower() == "today":
        d = datetime.date.today()
        return (d.year, d.month, d.day)
    m = re.fullmatch(r"([0-9]{4})-([0-9]{1,2})-([0-9]{1,2})", t)
    if m:
        return tuple(int(x) for x in m.groups())
    m = re.fullmatch(r"([0-9]{1,2})[/-]([0-9]{1,2})[/-]([0-9]{4})", t)
    if m:
        return (int(m.group(3)), int(m.group(2)), int(m.group(1)))
    m = re.fullmatch(r"(?:[^,0-9]+,\s*)?([0-9]{1,2})\s+([^\s0-9,]+)\s+([0-9]{4})",
                     t)
    if m:
        y, mo, d = int(m.group(3)), parse_month(m.group(2)), int(m.group(1))
        format_date((y, mo, d))  # raises ValueError for an impossible date
        return "%04d-%02d-%02d" % (y, mo, d)
    return None


def _interactive() -> int:
    print("Type a number to get Kirundi words, or Kirundi words to get the "
          "number.")
    print("Add a noun class after a number, for example: 5 8. "
          "Decimals (45.4), fractions (1/2) and negatives (-6) work too.\n"
          "Dates work both ways: 2026-12-03, 3/12/2026, today, or 3 Kigarama 2026.\n"
          "Empty line or q to quit.")
    while True:
        try:
            line = input("> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not line or line.lower() in ("q", "quit", "exit"):
            return 0
        try:
            parts = line.replace(",", "").split()
            ymd = _typed_date(line)
            if ymd:
                if isinstance(ymd, str):
                    print(ymd)
                else:
                    print(format_date(ymd, "long"))
                    print(format_date(ymd, "itariki"))
            elif "ibice" in line.lower():
                print(decimal_from_words(line))
            elif len(parts) == 1 and "." in parts[0]:
                print(decimal_to_words(parts[0]))
            elif len(parts) == 1 and "/" in parts[0]:
                print(fraction_to_words(parts[0]))
            elif len(parts) <= 2 and all(
                    re.fullmatch(r"-?[0-9]+", x) for x in parts):
                cls = int(parts[1]) if len(parts) == 2 else None
                print(to_words(int(parts[0]), cls))
            else:
                try:
                    print(from_words(line))
                except ValueError as first:
                    try:
                        print(fraction_from_words(line))
                    except ValueError:
                        raise first
        except (ValueError, TypeError) as exc:
            print("error: %s" % exc)


def main(argv: Optional[List[str]] = None) -> int:
    parser = _build()
    args = parser.parse_args(argv)
    if not args.cmd:
        parser.print_help()
        return 2
    if args.cmd == "interactive":
        return _interactive()
    try:
        print(_run(args))
    except (ValueError, TypeError) as exc:
        print("error: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
