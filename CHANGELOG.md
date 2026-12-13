# Changelog

## Unreleased

- Package metadata: more keywords and Python version classifiers on PyPI, status badges in the README.
- Docs: the grammar page no longer lists ordinals, fractions and negative numbers as missing.

## 1.0.0 (2026-12-03)

First release, in Python, Dart and JavaScript with the same behaviour.

- Numbers: `to_words` and `from_words` for -999,999,999,999 to 999,999,999,999, with noun class agreement and `haze` for negatives. Every number round-trips.
- Decimals: `decimal_to_words` and `decimal_from_words` (`45.4` is `mirongo ine na gatanu n'ibice bine`), including named denominators (`n'ivyijana`, `n'ivyigihumbi`, `n'ivyumuliyoni`, `n'ivyamiliyaridi`) and literal zeros after the point.
- Fractions: `fraction_to_words` and `fraction_from_words` (`13/454`, `icakabiri`, `haze bine vya gatanu`).
- Ordinals: `ordinal_to_words` and `ordinal_from_words` (`ica mbere`, `ica kabiri`, `ic'ijana`).
- Forgiving reader: any case, `na` or `n'`, joins without a space (`nabitanu`), `cumi` for ten, `zeru` for zero.
- `money_words` for amounts of francs.
- Dates: month and weekday names, `format_date` (long, short, `itariki` and custom patterns), `date_parts`, `parse_month`, `weekday`.
- Text: `normalize`, `fold`, `tokens` (elision aware), `expand_numbers`.
- Command line: `kirundi-text` with `num`, `words`, `ordinal`, `money`, `date`, `month`, `norm`, `fold`, `tokens`, `expand` and `interactive`.
- Shared test vectors (thousands of cases) run against all three languages.
