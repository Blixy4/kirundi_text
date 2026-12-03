# API reference

Names follow each language's style: Python `to_words`, JavaScript and Dart `toWords`.
Behaviour is identical; the same test vectors run against all three.

## Errors

| Situation | Python | JavaScript | Dart |
|---|---|---|---|
| Value out of range, wrong noun class, invalid date | `ValueError` | `RangeError` | `ArgumentError` |
| Text that is not a Kirundi number or month | `ValueError` | `RangeError` | `FormatException` |
| Wrong type (not an int, not a string) | `TypeError` | `TypeError` | compile-time |

## Numbers

| Python | JavaScript | Dart | Returns |
|---|---|---|---|
| `to_words(n, cls=None)` | `toWords(n, cls = null)` | `toWords(n, {cls})` | words for `-10**12 < n < 10**12`, negatives start with `haze`; `cls` is a noun class 1 to 15 |
| `from_words(text)` | `fromWords(text)` | `fromWords(text)` | the integer; accepts any class, any case, `na` or `n'` |
| `decimal_to_words(text)` | `decimalToWords(text)` | `decimalToWords(text)` | see "Decimals" below |
| `decimal_from_words(text)` | `decimalFromWords(text)` | `decimalFromWords(text)` | the inverse, as a string such as `"45.4"` |
| `fraction_to_words(text)` | `fractionToWords(text)` | `fractionToWords(text)` | `"13/454"` gives `cumi na bitatu vy'amajana ane na mirongo itanu na bine`; see "Fractions" below |
| `fraction_from_words(text)` | `fractionFromWords(text)` | `fractionFromWords(text)` | the inverse, as a string such as `"13/454"` |
| `money_words(amount)` | `moneyWords(amount)` | `moneyWords(amount)` | `ifaranga rimwe`, `amafaranga abiri`, `nta mafaranga` |
| `MAX_VALUE` | `MAX_VALUE` | `maxValue` | 999,999,999,999 |
| `SINGULAR_CLASSES`, `PLURAL_CLASSES` | same | `singularClasses`, `pluralClasses` | the class numbers each form accepts |

```python
to_words(1500)             # "igihumbi n'amajana atanu"
to_words(3, cls=2)         # "batatu"
to_words(1, cls=7)         # "kimwe"
to_words(3, cls=7)         # ValueError: class 7 is a singular class; use one of 2, 4, 6, 8, 10, 13 for two or more
from_words("MIRONGO IBIRI n’icenda")   # 29
```

`cls` rule: use a singular class for exactly one and a plural class for two or more. Zero ignores `cls`.

## Dates

| Python | JavaScript | Dart | Returns |
|---|---|---|---|
| `date_parts(value)` | `dateParts(y, m, d)` | `dateParts(y, m, d)` | the pieces: `weekday`, `Weekday`, `day`, `month`, `month_number`, `year` |
| `format_date(value, style="long")` | `formatDate(y, m, d, style)` or `formatDate(date, style)` | `formatDate(y, m, d, {style})`, `formatDateTime(dt, {style})` | `Kuwa kane, 3 Kigarama 2026` with `"short"`, `3 Kigarama 2026`; with `"itariki"`, `Itariki 3 Kigarama 2026` |
| `weekday(y, m, d)` | `weekday(y, m, d)` | `weekday(y, m, d)` | 0 = Monday ... 6 = Sunday |
| `weekday_name(y, m, d)` | `weekdayName(y, m, d)` | `weekdayName(y, m, d)` | `kuwa kane` |
| `month_name(m)` | `monthName(m)` | `monthName(m)` | `Kigarama` for 12 |
| `parse_month(name)` | `parseMonth(name)` | `parseMonth(name)` | 12 for `kigarama`, any case |
| `days_in_month(y, m)`, `is_leap(y)` | `daysInMonth`, `isLeap` | `daysInMonth`, `isLeap` | helpers |
| `MONTHS`, `WEEKDAYS` | same | `months`, `weekdays` | the name lists, Monday first |

In Python `value` is a `datetime.date`, a `datetime.datetime`, or a `(year, month, day)` tuple.
In JavaScript a `Date` uses its local calendar day.
Dates must be valid (`2026-02-29` raises) and the year must be 1 or later.

## Text

| Python | JavaScript | Dart | Returns |
|---|---|---|---|
| `normalize(text)` | `normalize(text)` | `normalize(text)` | NFC, one apostrophe character, single spaces, trimmed, case kept |
| `fold(text)` | `fold(text)` | `fold(text)` | `normalize`, lower-cased, accents removed: a search key |
| `tokens(text)` | `tokens(text)` | `tokens(text)` | words, elision apostrophe kept on the left piece |
| `expand_numbers(text)` | `expandNumbers(text)` | `expandNumbers(text)` | digit runs replaced by counting-form words |

```python
tokens("n'amajana abiri, na gatatu!")   # ["n'", "amajana", "abiri", "na", "gatatu"]
expand_numbers("Nafashe 3 abantu")      # "Nafashe gatatu abantu"
```

`expand_numbers` replaces plain ASCII digit runs. Strip thousands separators first. Numbers above 999,999,999,999 are left as they are, and leading zeros are ignored (`007` becomes `indwi`).
It uses the counting form because it cannot know which noun follows; call `to_words(n, cls)` yourself when you do.

## Decimals

`decimal_to_words("45.4")` takes a string, because `45.40` and `45.4` are different texts.

| Digits after the point | Reading | Example |
|---|---|---|
| no zero first | `n'ibice` + the digits as one class 8 number | `45.4` is `mirongo ine na gatanu n'ibice bine` |
| zero first, 2 digits in all | hundredths: `n'ivyijana` | `1.05` is `rimwe n'ivyijana bitanu` |
| zero first, 3 digits in all | thousandths: `n'ivyigihumbi` | `4.002` is `kane n'ivyigihumbi bibiri` |
| zero first, 6 digits in all | millionths: `n'ivyumuliyoni` | `3.000004` is `gatatu n'ivyumuliyoni bine` |
| zero first, 9 digits in all | billionths: `n'ivyamiliyaridi` (`ivyamiliyare` and `ivyamiliyari` are also read) | `1.000000005` is `kimwe n'ivyamiliyaridi bitanu` |
| zero first, any other length | zeros read one by one as `ubusa` | `2.00004` is `kabiri n'ibice ubusa ubusa ubusa ubusa bine` |

A leading `-` gives `haze` (minus): `-6.5` is `haze gatandatu n'ibice bitanu`. `-6` is `haze gatandatu`. The whole part of a decimal is plain counting (`rimwe`, `kane`). The pieces after the point, and both parts of a fraction, are counts of things, so a final 1 is `kimwe` and a final 4 is `bine`; a count of exactly one is `kimwe`. `decimal_from_words` reverses all of these and returns a string.

## Dates in any order

`style` can be your own pattern. Fields: `{weekday}` (`kuwa kane`), `{Weekday}` (`Kuwa kane`), `{day}`, `{month}`, `{month_number}`, `{year}`.

```python
format_date((2026, 12, 3), "{Weekday}, itariki {day} {month} {year}")  # Kuwa kane, itariki 3 Kigarama 2026
format_date((2026, 12, 3), "{day}/{month_number}/{year}")              # 3/12/2026
```

`date_parts` returns the pieces, for layouts a pattern cannot express. The day and year stay digits.

## Fractions

`fraction_to_words("13/454")` takes a string. The top is a class 8 count (`kimwe` for one), then `vya` (before a consonant) or `vy'` (before a vowel), then the bottom as a counting number. A leading `-` gives `haze`.

| Fraction | Reading |
|---|---|
| 1/2 | `icakabiri` (`ica kabiri` and `kimwe ca kabiri` are also read) |
| 1/3 | `icagatatu` |
| 1/7 | `kimwe c'indwi` |
| 5/100 | `bitanu vy'ijana` |
| 13/454 | `cumi na bitatu vy'amajana ane na mirongo itanu na bine` |
| -4/5 | `haze bine vya gatanu` |
| -1/2 | `haze icakabiri` |

The bottom must be at least 2. `fraction_from_words` reverses all of these and returns a string.

## Ordinals

`ordinal_to_words(n)` takes an int from 1 up. 1 is `ica mbere`, 2 is `ica kabiri`, 3 is `ica gatatu`, and from there it is `ica` plus the counting number (`ica kane`, `ica cumi`, `ica mirongo ibiri na rimwe`). `ordinal_from_words` reverses it and returns an int; it also reads the glued spelling (`icambere`, `icakabiri`). JavaScript is `ordinalToWords` and `ordinalFromWords`, Dart the same.

Note that `ica kabiri` is also one half. `fraction_from_words("ica kabiri")` gives `1/2`, and `ordinal_from_words("ica kabiri")` gives 2, so pick the function that matches what you are reading.
