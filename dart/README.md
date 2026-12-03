# kirundi_text

Numbers, dates and text tools for **Kirundi** (Ikirundi), the language of Burundi.
Pure Dart, no dependencies. Works in Flutter, on the server and on the web.
The same library exists for [Python](https://pypi.org/project/kirundi-text/) and [JavaScript](https://www.npmjs.com/package/kirundi_text) with identical behaviour.

![kirundi_text on the command line: numbers, decimals, fractions, ordinals and dates in Kirundi](https://raw.githubusercontent.com/Blixy4/kirundi_text/main/docs/images/cli.png)

## Install

```bash
dart pub add kirundi_text
```

## Numbers

```dart
import 'package:kirundi_text/kirundi_text.dart';

toWords(2026);               // ibihumbi bibiri na mirongo ibiri na gatandatu
toWords(1500);               // igihumbi n'amajana atanu
toWords(-6);                 // haze gatandatu
toWords(3, cls: 2);          // batatu            (abantu batatu)
toWords(21, cls: 2);         // mirongo ibiri n'umwe
fromWords("mirongo ibiri n'icenda");   // 29
moneyWords(15000);           // amafaranga ibihumbi cumi na bitanu
```

Numbers go from -999,999,999,999 to 999,999,999,999. Pass `cls` (a noun class from 1 to 15) so the last unit agrees with the counted noun:
a singular class for exactly one, a plural class (2, 4, 6, 8, 10, 13) for two or more.
`fromWords(toWords(n)) == n` for every number.

## Decimals, fractions and ordinals

Decimals and fractions are passed as strings and come back as strings.

```dart
decimalToWords('45.4');      // mirongo ine na gatanu n'ibice bine
decimalToWords('1.05');      // rimwe n'ivyijana bitanu
decimalFromWords("mirongo ine na gatanu n'ibice bine");   // 45.4
fractionToWords('13/454');   // cumi na bitatu vy'amajana ane na mirongo itanu na bine
fractionToWords('1/2');      // icakabiri
fractionFromWords('haze bine vya gatanu');   // -4/5
ordinalToWords(3);           // ica gatatu
ordinalToWords(1);           // ica mbere
ordinalFromWords('ica kabiri');   // 2
```

## Dates

```dart
formatDate(2026, 12, 3);                 // Kuwa kane, 3 Kigarama 2026
formatDate(2026, 12, 3, style: 'short'); // 3 Kigarama 2026
formatDate(2026, 12, 3, style: 'itariki'); // Itariki 3 Kigarama 2026
formatDate(2026, 12, 3, style: '{Weekday} {day} {month}'); // your own pattern
formatDateTime(DateTime.now());
monthName(12);                           // Kigarama
parseMonth('kigarama');                  // 12
weekday(2026, 12, 3);                    // 3  (Monday = 0)
```

## Text

```dart
normalize("n’amajana  abiri");   // n'amajana abiri
fold('Éducation');                    // education
tokens("n'amajana abiri");            // [n', amajana, abiri]
expandNumbers('Nafashe 3 abantu');    // Nafashe gatatu abantu
```

Dart has no built-in Unicode normalization, so `normalize` and `fold` cover the common Latin accents (French and Latin Extended-A).

## Errors

`ArgumentError` for out-of-range values, wrong noun classes and invalid dates. `FormatException` for text that is not a Kirundi number or month.

## More

- [Grammar and conventions](https://github.com/Blixy4/kirundi_text/blob/main/docs/grammar.md)
- [API reference](https://github.com/Blixy4/kirundi_text/blob/main/docs/api.md)
- [Source and issues](https://github.com/Blixy4/kirundi_text)

MIT licensed.
