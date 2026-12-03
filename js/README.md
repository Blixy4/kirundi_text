# kirundi_text

Numbers, dates and text tools for **Kirundi** (Ikirundi), the language of Burundi.
Zero dependencies, ES module, TypeScript types included. Node 18+ and browsers.
The same library exists for [Python](https://pypi.org/project/kirundi-text/) and [Dart](https://pub.dev/packages/kirundi_text) with identical behaviour.

![kirundi_text on the command line: numbers, decimals, fractions, ordinals and dates in Kirundi](https://raw.githubusercontent.com/Blixy4/kirundi_text/main/docs/images/cli.png)

```bash
npm install kirundi_text
```

```js
import {
  toWords, fromWords, decimalToWords, decimalFromWords,
  fractionToWords, fractionFromWords, ordinalToWords, ordinalFromWords,
  moneyWords, formatDate, dateParts, parseMonth,
  normalize, fold, tokens, expandNumbers,
} from "kirundi_text";

toWords(1500);                       // "igihumbi n'amajana atanu"
toWords(-6);                         // "haze gatandatu"
toWords(3, 2);                       // "batatu"       (abantu batatu)
fromWords("mirongo ibiri n'icenda");   // 29
decimalToWords("45.4");              // "mirongo ine na gatanu n'ibice bine"
fractionToWords("-4/5");             // "haze bine vya gatanu"
ordinalToWords(3);                   // "ica gatatu"
moneyWords(15000);                   // "amafaranga ibihumbi cumi na bitanu"
formatDate(2026, 12, 3);             // "Kuwa kane, 3 Kigarama 2026"
formatDate(2026, 12, 3, "itariki");  // "Itariki 3 Kigarama 2026"
formatDate(2026, 12, 3, "{Weekday} {day} {month}");  // your own pattern
parseMonth("kigarama");              // 12
tokens("n'amajana abiri");           // ["n'", "amajana", "abiri"]
expandNumbers("Nafashe 3 abantu");   // "Nafashe gatatu abantu"
```

Numbers go from -999,999,999,999 to 999,999,999,999. The optional second argument of `toWords` is a noun class (1 to 15):
a singular class for exactly one, a plural class (2, 4, 6, 8, 10, 13) for two or more.
`fromWords(toWords(n)) === n` for every number. Decimals and fractions are passed as strings (`"45.4"`, `"13/454"`)
and come back as strings. Bad input throws `RangeError` or `TypeError`.

- [Grammar and conventions](https://github.com/Blixy4/kirundi_text/blob/main/docs/grammar.md)
- [API reference](https://github.com/Blixy4/kirundi_text/blob/main/docs/api.md)

MIT licensed.
