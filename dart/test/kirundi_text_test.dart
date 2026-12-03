import 'dart:convert';
import 'dart:io';

import 'package:kirundi_text/kirundi_text.dart';
import 'package:test/test.dart';

void main() {
  final v = jsonDecode(File('test/vectors.json').readAsStringSync())
      as Map<String, dynamic>;
  List<Map<String, dynamic>> rows(String key) =>
      (v[key] as List).cast<Map<String, dynamic>>();

  test('toWords matches vectors', () {
    for (final c in rows('toWords')) {
      expect(toWords(c['n'] as int, cls: c['cls'] as int?), c['words'],
          reason: '$c');
    }
  });

  test('toWords errors', () {
    for (final c in rows('toWordsErrors')) {
      expect(() => toWords(c['n'] as int, cls: c['cls'] as int?),
          throwsArgumentError,
          reason: '$c');
    }
  });

  test('fromWords matches vectors', () {
    for (final c in rows('fromWords')) {
      expect(fromWords(c['words'] as String), c['n'], reason: '$c');
    }
    for (final w in (v['fromWordsErrors'] as List).cast<String>()) {
      expect(() => fromWords(w), throwsFormatException, reason: w);
    }
  });

  test('round trip sweep', () {
    for (var n = 0; n < 30000; n++) {
      expect(fromWords(toWords(n)), n);
    }
    for (var q = 2; q < 200; q++) {
      for (final rem in const [1, 2, 8, 9, 10, 11, 18, 19, 20, 21, 100, 108]) {
        for (final base in const [1000, 1000000, 1000000000]) {
          final n = q * base + rem;
          for (final cls in const <int?>[null, 8, 2]) {
            expect(fromWords(toWords(n, cls: cls)), n);
          }
        }
      }
    }
    expect(fromWords(toWords(maxValue)), maxValue);
  });

  test('decimals', () {
    for (final c in rows('decimals')) {
      expect(decimalToWords(c['in'] as String), c['words']);
      expect(decimalFromWords(c['words'] as String), c['in']);
    }
    for (final c in rows('decimalVariants')) {
      expect(decimalFromWords(c['words'] as String), c['out']);
    }
    for (final bad in (v['decimalErrors'] as List)) {
      expect(() => decimalToWords(bad as String), throwsArgumentError);
    }
  });

  test('ordinals', () {
    for (final c in rows('ordinals')) {
      expect(ordinalToWords(c['in'] as int), c['words']);
      expect(ordinalFromWords(c['words'] as String), c['in']);
    }
    for (final c in rows('ordinalVariants')) {
      expect(ordinalFromWords(c['words'] as String), c['out']);
    }
    for (final bad in (v['ordinalErrors'] as List)) {
      expect(() => ordinalFromWords(bad as String), throwsFormatException);
    }
    expect(() => ordinalToWords(0), throwsArgumentError);
  });

  test('fractions', () {
    for (final c in rows('fractions')) {
      expect(fractionToWords(c['in'] as String), c['words']);
      expect(fractionFromWords(c['words'] as String), c['in']);
    }
    for (final c in rows('fractionVariants')) {
      expect(fractionFromWords(c['words'] as String), c['out']);
    }
    for (final bad in (v['fractionErrors'] as List)) {
      expect(() => fractionToWords(bad as String), throwsArgumentError);
    }
  });

  test('date patterns', () {
    for (final c in rows('datePatterns')) {
      final ymd = (c['ymd'] as List).cast<int>();
      expect(formatDate(ymd[0], ymd[1], ymd[2], style: c['pattern'] as String), c['out']);
    }
    for (final bad in (v['datePatternErrors'] as List)) {
      expect(() => formatDate(2026, 12, 3, style: bad as String), throwsArgumentError);
    }
    expect(dateParts(2026, 12, 3)['Weekday'], 'Kuwa kane');
  });

  test('money', () {
    for (final c in rows('money')) {
      expect(moneyWords(c['amount'] as int), c['words']);
    }
  });

  test('dates', () {
    for (final c in rows('dates')) {
      final ymd = (c['ymd'] as List).cast<int>();
      expect(weekday(ymd[0], ymd[1], ymd[2]), c['weekday']);
      expect(formatDate(ymd[0], ymd[1], ymd[2]), c['long']);
      expect(formatDate(ymd[0], ymd[1], ymd[2], style: 'short'), c['short']);
      expect(formatDateTime(DateTime(ymd[0], ymd[1], ymd[2])), c['long']);
    }
    for (final e in (v['dateErrors'] as List)) {
      final ymd = (e as List).cast<int>();
      expect(() => formatDate(ymd[0], ymd[1], ymd[2]), throwsArgumentError);
    }
    expect(() => formatDate(2026, 12, 3, style: 'medium'), throwsArgumentError);
  });

  test('weekday matches DateTime', () {
    var d = DateTime.utc(1900, 1, 1);
    final end = DateTime.utc(2101, 1, 1);
    while (d.isBefore(end)) {
      expect(weekday(d.year, d.month, d.day), d.weekday - 1);
      d = d.add(const Duration(days: 37));
    }
  });

  test('months', () {
    for (final c in rows('months')) {
      expect(monthName(c['month'] as int), c['name']);
      expect(parseMonth(c['name'] as String), c['month']);
    }
    for (final c in rows('monthParse')) {
      expect(parseMonth(c['name'] as String), c['month']);
    }
    for (final n in (v['monthParseErrors'] as List).cast<String>()) {
      expect(() => parseMonth(n), throwsFormatException);
    }
  });

  test('text tools', () {
    for (final c in rows('normalize')) {
      expect(normalize(c['in'] as String), c['out']);
    }
    for (final c in rows('fold')) {
      expect(fold(c['in'] as String), c['out']);
    }
    for (final c in rows('tokens')) {
      expect(tokens(c['in'] as String), (c['out'] as List).cast<String>());
    }
    for (final c in rows('expand')) {
      expect(expandNumbers(c['in'] as String), c['out']);
    }
  });
}
