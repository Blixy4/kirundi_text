# Grammar and conventions

This page lists exactly what the library produces, so you can compare it with your own usage and change a table if your standard differs.

## Counting forms (no noun)

| n | word | n | word |
|---|---|---|---|
| 0 | ubusa | 6 | gatandatu |
| 1 | rimwe | 7 | indwi |
| 2 | kabiri | 8 | umunani |
| 3 | gatatu | 9 | icenda |
| 4 | kane | 10 | icumi |
| 5 | gatanu | | |

## Building bigger numbers

| Range | Rule | Example |
|---|---|---|
| 11 to 19 | `cumi` + join + unit | 11 `cumi na rimwe`, 19 `cumi n'icenda` |
| 20 to 90 | `mirongo` + tens digit (`ibiri`, `itatu`, `ine`, `itanu`, `itandatu`, `indwi`, `inani`, `icenda`) | 20 `mirongo ibiri`, 21 `mirongo ibiri na rimwe`, 70 `mirongo indwi` |
| 100 | `ijana` | 101 `ijana na rimwe` |
| 200 to 900 | `amajana` + `abiri`, `atatu`, `ane`, `atanu`, `atandatu`, `indwi`, `umunani`, `icenda` | 250 `amajana abiri na mirongo itanu` |
| 1,000 | `igihumbi` | 1,500 `igihumbi n'amajana atanu` |
| 2,000 and up | `ibihumbi` + number agreeing with class 8 | 2,000 `ibihumbi bibiri` |
| millions | `miliyoni imwe`, then `miliyoni` + number agreeing with class 10 | 2,000,000 `miliyoni zibiri` |
| billions | `miliyari imwe`, then `miliyari` + number agreeing with class 10 | 3,000,000,000 `miliyari zitatu` |

**Joining.** Parts are joined with `na`. Before a word that starts with a vowel it becomes `n'`
(`mirongo ibiri n'icenda`, `igihumbi n'amajana atanu`). Teens use the bare form `cumi`, so 110 is `ijana n'icumi`
while 111 is `ijana na cumi na rimwe`.

## Noun class agreement

Pass a class number to agree with the counted noun: `to_words(3, cls=2)` gives `batatu` for `abantu`.

| Class | Example noun | Plural class used for 2 or more | Forms of 2, 3 |
|---|---|---|---|
| 1 / 2 | umuntu / abantu | 2 | babiri, batatu |
| 3 / 4 | umuti / imiti | 4 | ibiri, itatu |
| 5 / 6 | ijambo / amajambo | 6 | abiri, atatu |
| 7 / 8 | igitabo / ibitabo | 8 | bibiri, bitatu |
| 9 / 10 | inzu / inzu | 10 | zibiri, zitatu |
| 12 / 13 | akantu / utuntu | 13 | tubiri, tutatu |

Rules:

- **Exactly one** takes a singular class (1, 3, 5, 7, 9, 11, 12, 14, 15): `umwe`, `rimwe`, `kimwe`, `imwe`, `rumwe`, `kamwe`, `bumwe`, `kumwe`.
- **Two or more** takes a plural class (2, 4, 6, 8, 10, 13). Passing the wrong kind raises an error.
- **Only the last unit agrees.** Tens, hundreds and thousand words are fixed nouns with their own agreement:
  `abantu mirongo ibiri na batatu`.
- **A trailing one in a larger number** uses the singular partner of the plural class: 21 people is `mirongo ibiri n'umwe`, 21 things (class 8) is `mirongo ibiri na kimwe`.
- **8, 9 and 10** never change (`umunani`, `icenda`, `icumi`).
- The stems for 4 to 6 are `ne`, `tanu`, `tandatu`, so class 2 gives `bane`, `batanu`, `batandatu`.
- **Seven** adds `rindwi` to the class prefix for classes 2, 8 and 13 (`barindwi`, `birindwi`, `turindwi`) and is plain `indwi` for classes 4, 6 and 10 (`mirongo indwi`, `amajana indwi`).

## Choices this library makes

These are conventions where usage varies or where the rule is a design decision, so you know what to change if you need a different standard.

1. **One standard form per number.** Where more than one spelling is in use, the table above is the single one produced. `from_words` is more forgiving: any case, `na` or `n'`, curly or straight apostrophes.
2. **Two forms for 70.** `mirongo indwi` is produced; `mirongo irindwi` is also in common use and `from_words` reads it.
3. **Telling similar numbers apart.** Kirundi puts the number after the noun, so some numbers could be read two ways. The library uses these forms, which come from a fluent speaker:
   - 29,000 is `ibihumbi mirongo ibiri n'icenda` and 20,009 is `ibihumbi mirongo ibiri na cenda` (a separate 9 after `na` loses its first vowel). The same pattern is applied to 8 (`na munani`), by analogy with the 9 form.
   - 200,018 is `ibihumbi amajana abiri na cumi n'umunani` and 218,000 is `ibihumbi amajana abiri n'ibihumbi cumi n'umunani`. A multiplier with hundreds and a teen or a single unit repeats the noun for the smaller part. A multiplier with hundreds, tens and units is read once, with no repeat: 999,000 is `ibihumbi amajana icenda na mirongo icenda n'icenda`, and 999,999,999,999 reads each group of three digits the same way. The same rules are applied to `miliyoni` and `miliyari`.
   - 200,030 is `ibihumbi amajana abiri n'itatu` and 900,099 is `ibihumbi amajana cenda n'icenda n'icenda`. After plain hundreds the word `mirongo` is dropped and the tens digit keeps its agreeing form (`itatu`, `icenda`), with the units after it (`200,025` is `ibihumbi amajana abiri n'ibiri na gatanu`). Nine hundred becomes `amajana cenda` in this form. Seventy is `irindwi` here, because `indwi` is seven. Since `n'icenda` now means 90 in this position, a lone 9 uses the `na` form: 200,009 is `ibihumbi amajana abiri na cenda`, while 200,008 stays `ibihumbi amajana abiri n'umunani` (eighty is `inani`). The same applies to `miliyoni` and `miliyari`.
   - **A comma, as a last resort.** If a remainder written with a noun class has the same form as the multiplier (for example 20,001 counted with class 8, 20,000,007, or 200,003 counted with class 4, whose `itatu` would otherwise read as thirty), the library writes `ibihumbi mirongo ibiri, na kimwe` so `from_words` can read it back. This is the library's own convention, not Kirundi orthography, and it only appears in that rare case.
4. **Seven in classes 4, 6 and 10.** Plain `indwi`. Classes 4 (tens) and 6 (hundreds) come from a fluent speaker; class 10 follows the same pattern.
5. **Millions and billions** agree as class 10 loan nouns: `miliyoni zibiri`, `miliyoni imwe`.
6. **Money.** `ifaranga rimwe` for one, `amafaranga` + class 6 agreement for more, `nta mafaranga` for zero.
7. **Zero** is `ubusa`, with or without a class. `from_words` also accepts `zeru`.
8. **Not included yet:** time of day. Ordinals (`ica mbere`, `ic'ijana`), fractions and negative numbers (`haze`) are supported.

## Dates

Months: Nzero, Ruhuhuma, Ntwarante, Ndamukiza, Rusama, Ruheshi, Mukakaro, Myandagaro, Nyakanga, Gitugutu, Munyonyo, Kigarama.

Weekdays, Monday first: kuwa mbere, kuwa kabiri, kuwa gatatu, kuwa kane, kuwa gatanu, kuwa gatandatu, ku wamungu. Sunday also has the name kwiyinga, which the library does not produce.

Long format: `Kuwa kane, 3 Kigarama 2026`. Short format: `3 Kigarama 2026`. Weekdays are computed from the date itself, so there is no dependency on a date library and the three languages agree.

## Text tools

- `normalize`: Unicode NFC, one apostrophe character (curly, modifier and backtick forms become `'`), single spaces, zero-width characters removed. Case is kept.
- `fold`: `normalize`, then lower case, then accents and tone marks removed. Use it as a search key.
- `tokens`: words with the elision apostrophe kept on the left piece: `n'amajana abiri` gives `n'`, `amajana`, `abiri`.
- `expand_numbers`: replaces runs of ASCII digits with counting-form words, for speech output.

Dart has no built-in Unicode normalization, so the Dart `normalize` and `fold` use a table of the common Latin accents (French and Latin Extended-A). A script, `tools/check_dart_tables.py`, checks that table against the Unicode standard. Python and JavaScript use the full Unicode tables.
