"""Kirundi month and weekday names and date formatting."""

import re
import unicodedata
from typing import Tuple, Union
import datetime as _dt

MONTHS = (
    "Nzero", "Ruhuhuma", "Ntwarante", "Ndamukiza", "Rusama", "Ruheshi",
    "Mukakaro", "Myandagaro", "Nyakanga", "Gitugutu", "Munyonyo", "Kigarama",
)

# Index 0 is Monday.
WEEKDAYS = (
    "kuwa mbere", "kuwa kabiri", "kuwa gatatu", "kuwa kane", "kuwa gatanu",
    "kuwa gatandatu", "ku wamungu",
)

_T = (0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4)


def is_leap(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(year: int, month: int) -> int:
    if not 1 <= month <= 12:
        raise ValueError("month must be 1 to 12")
    if month == 2:
        return 29 if is_leap(year) else 28
    return 30 if month in (4, 6, 9, 11) else 31


def _check(year: int, month: int, day: int) -> None:
    for v in (year, month, day):
        if isinstance(v, bool) or not isinstance(v, int):
            raise TypeError("year, month and day must be ints")
    if year < 1:
        raise ValueError("year must be 1 or later")
    if not 1 <= day <= days_in_month(year, month):
        raise ValueError("invalid date %04d-%02d-%02d" % (year, month, day))


def weekday(year: int, month: int, day: int) -> int:
    """Day of week with Monday = 0 and Sunday = 6."""
    _check(year, month, day)
    y = year - (1 if month < 3 else 0)
    sunday0 = (y + y // 4 - y // 100 + y // 400 + _T[month - 1] + day) % 7
    return (sunday0 + 6) % 7


def month_name(month: int) -> str:
    """Kirundi name of a month, 1 = Nzero ... 12 = Kigarama."""
    if isinstance(month, bool) or not isinstance(month, int) or not 1 <= month <= 12:
        raise ValueError("month must be an int from 1 to 12")
    return MONTHS[month - 1]


def weekday_name(year: int, month: int, day: int) -> str:
    return WEEKDAYS[weekday(year, month, day)]


def _fold(s: str) -> str:
    s = unicodedata.normalize("NFD", s.strip().lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


_MONTH_KEYS = {_fold(m): i + 1 for i, m in enumerate(MONTHS)}


def parse_month(name: str) -> int:
    """Month number from a Kirundi month name (any case)."""
    key = _fold(name)
    if key not in _MONTH_KEYS:
        raise ValueError("unknown month %r" % (name,))
    return _MONTH_KEYS[key]


DateLike = Union[_dt.date, Tuple[int, int, int]]


def _ymd(value: DateLike) -> Tuple[int, int, int]:
    if isinstance(value, _dt.date):
        return value.year, value.month, value.day
    y, m, d = value
    return y, m, d


def date_parts(value: DateLike) -> dict:
    """The pieces of a date, so you can lay them out in any order.

    Keys: ``weekday`` ("kuwa kane"), ``Weekday`` ("Kuwa kane"), ``day`` (3),
    ``month`` ("Kigarama"), ``month_number`` (12) and ``year`` (2026).
    """
    y, m, d = _ymd(value)
    _check(y, m, d)
    wd = WEEKDAYS[weekday(y, m, d)]
    return {"weekday": wd, "Weekday": wd[0].upper() + wd[1:], "day": d,
            "month": MONTHS[m - 1], "month_number": m, "year": y}


def format_date(value: DateLike, style: str = "long") -> str:
    """Format a date.

    ``value`` is a ``datetime.date`` (or datetime) or a ``(year, month, day)``
    tuple. ``style`` is one of

    * ``"long"``: ``Kuwa kane, 3 Kigarama 2026``
    * ``"short"``: ``3 Kigarama 2026``
    * ``"itariki"``: ``Itariki 3 Kigarama 2026``
    * or your own pattern with ``{weekday}``, ``{Weekday}``, ``{day}``,
      ``{month}``, ``{month_number}`` and ``{year}``, for example
      ``"{Weekday}, itariki {day} {month} {year}"``.
    """
    parts = date_parts(value)
    core = "%d %s %d" % (parts["day"], parts["month"], parts["year"])
    if style == "short":
        return core
    if style == "itariki":
        return "Itariki " + core
    if style == "long":
        return parts["Weekday"] + ", " + core
    if "{" in style:
        def fill(m):
            if m.group(1) not in parts:
                raise ValueError("unknown date field {%s}; use one of %s" % (
                    m.group(1), ", ".join("{%s}" % k for k in parts)))
            return str(parts[m.group(1)])
        return re.sub(r"\{(\w+)\}", fill, style)
    raise ValueError("style must be 'long', 'short', 'itariki' or a pattern "
                     "such as '{day} {month} {year}'")
