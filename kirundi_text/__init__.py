"""kirundi_text: numbers, dates and text tools for Kirundi (Ikirundi).

Pure standard library, Python 3.8+.
"""

from .dates import (  # noqa: F401
    MONTHS, WEEKDAYS, date_parts, days_in_month, format_date, is_leap, month_name,
    parse_month, weekday, weekday_name,
)
from .nums import (  # noqa: F401
    MAX_VALUE, PLURAL_CLASSES, SINGULAR_CLASSES, decimal_from_words,
    decimal_to_words, fraction_from_words, fraction_to_words, from_words,
    money_words, ordinal_from_words, ordinal_to_words, to_words,
)
from .textnorm import expand_numbers, fold, normalize, tokens  # noqa: F401

__version__ = "1.0.0"

__all__ = [
    "MONTHS", "WEEKDAYS", "MAX_VALUE", "PLURAL_CLASSES", "SINGULAR_CLASSES",
    "date_parts", "days_in_month", "decimal_from_words", "decimal_to_words", "expand_numbers", "fraction_from_words",
    "fraction_to_words", "fold", "format_date", "from_words",
    "is_leap", "money_words", "ordinal_from_words", "ordinal_to_words", "month_name", "normalize", "parse_month",
    "to_words", "tokens", "weekday", "weekday_name", "__version__",
]
