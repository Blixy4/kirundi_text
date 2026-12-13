# kirundi_text

[![PyPI](https://img.shields.io/pypi/v/kirundi_text?label=PyPI)](https://pypi.org/project/kirundi-text/)
[![pub.dev](https://img.shields.io/pub/v/kirundi_text?label=pub.dev)](https://pub.dev/packages/kirundi_text)
[![npm](https://img.shields.io/npm/v/kirundi_text?label=npm)](https://www.npmjs.com/package/kirundi_text)
[![Tests](https://github.com/Blixy4/kirundi_text/actions/workflows/test.yml/badge.svg)](https://github.com/Blixy4/kirundi_text/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](https://github.com/Blixy4/kirundi_text/blob/main/LICENSE)

Numbers, dates and text tools for **Kirundi** (Ikirundi), the language of Burundi.
One small library with the same behaviour in **Python**, **Dart** and **JavaScript**, and a command line.
No dependencies. MIT licensed.

![kirundi-text on the command line: 1500 is igihumbi n'amajana atanu, 200030 is ibihumbi amajana abiri n'itatu, 45.4 is mirongo ine na gatanu n'ibice bine, -4/5 is haze bine vya gatanu, the 100th is ic'ijana](https://raw.githubusercontent.com/Blixy4/kirundi_text/main/docs/images/cli.png)

## What it does

| Area | Functions | Use it for |
|---|---|---|
| Numbers | `to_words`, `from_words` | receipts, forms, voice output, parsing typed amounts; negatives start with `haze` |
| Decimals | `decimal_to_words`, `decimal_from_words` | `45.4` is `mirongo ine na gatanu n'ibice bine` |
| Fractions | `fraction_to_words`, `fraction_from_words` | `13/454`, `1/2` is `icakabiri` |
| Ordinals | `ordinal_to_words`, `ordinal_from_words` | `ica mbere`, `ica kabiri`, `ica gatatu` |
| Money | `money_words` | amounts of francs in words |
| Dates | `format_date`, `date_parts`, `month_name`, `parse_month`, `weekday` | calendars, reminders, reports; long, short and `itariki` styles, or your own pattern |
| Text | `normalize`, `fold`, `tokens`, `expand_numbers` | search, dictionaries, datasets, text-to-speech |

Numbers go from -999,999,999,999 to 999,999,999,999 and agree with the noun class of the thing counted
(`abantu batatu`, `ibintu bitatu`, `inzu zitatu`). Every number round-trips:
`from_words(to_words(n)) == n`, checked for all numbers up to 30,000, thousands of random large numbers
and every boundary where words could be read two ways.

The reader is forgiving: any case, `na` or `n'`, curly apostrophes, and joins written without a space (`nabitanu`).

## Install

| Language | Command | Package |
|---|---|---|
| Python 3.8+ (library) | `pip install kirundi_text` | `kirundi_text` |
| Command line | `pipx install kirundi_text` | `kirundi_text` |
| Dart / Flutter | `dart pub add kirundi_text` | `kirundi_text` |
| JavaScript (Node 18+, browsers) | `npm install kirundi_text` | `kirundi_text` |

All three packages have the same name. The command line tool installed by the Python package is called `kirundi-text`.

### Command line: use pipx

[pipx](https://pipx.pypa.io) installs a command line tool in its own isolated environment and puts the command on your PATH. It works the same on every system and never touches your system Python.

```bash
pipx install kirundi_text
kirundi-text num 1500        # igihumbi n'amajana atanu
```

If you do not have pipx yet:

| System | Install pipx |
|---|---|
| Windows | `py -m pip install --user pipx` then `py -m pipx ensurepath` |
| macOS | `brew install pipx` then `pipx ensurepath` |
| Ubuntu, Debian, Linux Mint | `sudo apt install pipx` then `pipx ensurepath` |

Close and reopen your terminal after `ensurepath`. To update later: `pipx upgrade kirundi_text`.

### Library in a Python project: use a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install kirundi_text
```

On Debian, Ubuntu and Linux Mint, running `pip install` outside a virtual environment stops with
`error: externally-managed-environment`. That is the system protecting its own Python, not a problem with this package.
Use pipx for the command line, or a virtual environment as above for the library. Avoid `--break-system-packages`.

## Use it

![kirundi_text in a Python session: to_words, decimal_to_words, fraction_to_words, ordinal_to_words, from_words and format_date](https://raw.githubusercontent.com/Blixy4/kirundi_text/main/docs/images/library.png)

**Python**

```python
from kirundi_text import (
    to_words, from_words, decimal_to_words, fraction_to_words,
    ordinal_to_words, format_date, fold,
)

to_words(2026)                 # 'ibihumbi bibiri na mirongo ibiri na gatandatu'
to_words(-6)                   # 'haze gatandatu'
to_words(21, cls=2)            # "mirongo ibiri n'umwe"   (abantu mirongo ibiri n'umwe)
from_words("igihumbi n'amajana atanu")   # 1500
decimal_to_words("1.05")       # "rimwe n'ivyijana bitanu"
fraction_to_words("13/454")    # "cumi na bitatu vy'amajana ane na mirongo itanu na bine"
ordinal_to_words(3)            # 'ica gatatu'
format_date((2026, 12, 3), "itariki")   # 'Itariki 3 Kigarama 2026'
fold("Éducation")              # 'education'
```

**Dart**

```dart
import 'package:kirundi_text/kirundi_text.dart';

toWords(1500);                        // igihumbi n'amajana atanu
toWords(3, cls: 2);                   // batatu
fromWords("mirongo ibiri n'icenda");  // 29
decimalToWords('45.4');               // mirongo ine na gatanu n'ibice bine
fractionToWords('-4/5');              // haze bine vya gatanu
ordinalToWords(3);                    // ica gatatu
formatDate(2026, 12, 3, style: 'itariki');  // Itariki 3 Kigarama 2026
```

**JavaScript**

```js
import { toWords, fromWords, decimalToWords, fractionToWords, ordinalToWords, formatDate, expandNumbers } from "kirundi_text";

toWords(1500);                       // "igihumbi n'amajana atanu"
fromWords("mirongo ibiri n'icenda");   // 29
decimalToWords("45.4");              // "mirongo ine na gatanu n'ibice bine"
fractionToWords("13/454");           // "cumi na bitatu vy'amajana ane na mirongo itanu na bine"
ordinalToWords(3);                   // "ica gatatu"
formatDate(2026, 12, 3, "itariki");  // "Itariki 3 Kigarama 2026"
expandNumbers("Nafashe 3 abantu");   // "Nafashe gatatu abantu"
```

## Documentation

- [API reference](https://github.com/Blixy4/kirundi_text/blob/main/docs/api.md): every function in all three languages
- [Grammar and conventions](https://github.com/Blixy4/kirundi_text/blob/main/docs/grammar.md): the exact number rules, noun classes, and the choices this library makes
- [Command line](https://github.com/Blixy4/kirundi_text/blob/main/docs/cli.md)
- [Development](https://github.com/Blixy4/kirundi_text/blob/main/docs/development.md): tests, shared vectors, releasing

## How the three languages stay identical

The logic is written once in Python and ported by hand. All three versions run the same
[`tests/vectors.json`](https://github.com/Blixy4/kirundi_text/blob/main/tests/vectors.json)
(thousands of number cases plus decimals, fractions, ordinals, dates, money and text). A list of expected words
given by a fluent speaker is checked before the vectors are generated, so a bug in the reference cannot quietly
become the expected answer.

## Related

[burundi-map](https://github.com/Blixy4/burundi-map): the same style of library for Burundi's provinces, communes, zones and collines.

## Contributing

A wrong form or a missing rule is a small fix: edit the table in `kirundi_text/nums.py`
(or the matching table in `js/kirundi.mjs` and `dart/lib/kirundi_text.dart`), add a case to
`tools/gen_vectors.py`, and run `python tools/gen_vectors.py`. See the development guide.

## Licence

MIT. See [LICENSE](https://github.com/Blixy4/kirundi_text/blob/main/LICENSE).
