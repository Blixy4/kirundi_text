/// Numbers, dates and text tools for Kirundi (Ikirundi). No dependencies.
///
/// Mirrors the Python and JavaScript versions; all three are tested against
/// the same `vectors.json`.
library kirundi_text;

const String version = '1.0.0';

/// Largest number [toWords] accepts.
const int maxValue = 999999999999;

const String _vowels = 'aeiou';

const Map<int, String> _count = {
  1: 'rimwe', 2: 'kabiri', 3: 'gatatu', 4: 'kane', 5: 'gatanu',
  6: 'gatandatu', 7: 'indwi', 8: 'umunani', 9: 'icenda',
};
const Map<int, String> _tens = {
  2: 'ibiri', 3: 'itatu', 4: 'ine', 5: 'itanu', 6: 'itandatu', 7: 'indwi',
  8: 'inani', 9: 'icenda',
};
const Map<int, String> _one = {
  1: 'umwe', 3: 'umwe', 5: 'rimwe', 7: 'kimwe', 9: 'imwe',
  11: 'rumwe', 12: 'kamwe', 14: 'bumwe', 15: 'kumwe',
};
const Map<int, int> _pluralToSingular = {2: 1, 4: 3, 6: 5, 8: 7, 10: 9, 13: 12};
const Map<int, String> _prefix = {2: 'ba', 4: 'i', 6: 'a', 8: 'bi', 10: 'zi', 13: 'tu'};
const Map<int, String> _stem = {
  2: 'biri', 3: 'tatu', 4: 'ne', 5: 'tanu', 6: 'tandatu', 7: 'rindwi',
};

/// 7 is plain "indwi" for these classes and prefix + "rindwi" for the others.
const List<int> _indwiClasses = [4, 6, 10];

/// Plural noun classes (use with two or more).
const List<int> pluralClasses = [2, 4, 6, 8, 10, 13];

/// Singular noun classes (use with exactly one).
const List<int> singularClasses = [1, 3, 5, 7, 9, 11, 12, 14, 15];

String _join(List<String> parts) {
  final out = StringBuffer(parts[0]);
  for (var i = 1; i < parts.length; i++) {
    final p = parts[i];
    out.write(_vowels.contains(p[0]) ? " n'" : ' na ');
    out.write(p);
  }
  return out.toString();
}

String _unit(int d, int? cls, bool compound) {
  if (cls == null) return _count[d]!;
  if (d == 1) {
    if (_one.containsKey(cls)) return _one[cls]!;
    if (compound && _pluralToSingular.containsKey(cls)) {
      return _one[_pluralToSingular[cls]!]!;
    }
    throw ArgumentError('class $cls cannot count exactly one');
  }
  if (d == 8 || d == 9) return _count[d]!;
  if (!_prefix.containsKey(cls)) {
    throw ArgumentError('class $cls is not a plural class');
  }
  if (d == 7 && _indwiClasses.contains(cls)) return _count[7]!;
  return _prefix[cls]! + _stem[d]!;
}

String _below1000(int n, int? cls, bool compound) {
  final parts = <String>[];
  final h = n ~/ 100;
  final r = n % 100;
  if (h == 1) {
    parts.add('ijana');
  } else if (h > 1) {
    parts.add('amajana ${_unit(h, 6, true)}');
  }
  if (r != 0) {
    if (r == 10) {
      parts.add('icumi');
    } else if (r > 10 && r < 20) {
      parts.add(_join(['cumi', _unit(r - 10, cls, compound)]));
    } else if (r < 10) {
      parts.add(_unit(r, cls, compound));
    } else {
      final t = r ~/ 10;
      final u = r % 10;
      var s = 'mirongo ${_tens[t]}';
      if (u != 0) s = _join([s, _unit(u, cls, compound)]);
      parts.add(s);
    }
  }
  return _join(parts);
}

class _Group {
  const _Group(this.size, this.oneWord, this.noun, this.cls);
  final int size;
  final String oneWord;
  final String noun;
  final int cls;
}

const List<_Group> _groups = [
  _Group(1000000000, 'miliyari imwe', 'miliyari', 10),
  _Group(1000000, 'miliyoni imwe', 'miliyoni', 10),
  _Group(1000, 'igihumbi', 'ibihumbi', 8),
];

String _words(int n, int? cls, bool compound) {
  for (final g in _groups) {
    final q = n ~/ g.size;
    if (q == 0) continue;
    final rem = n % g.size;
    var rest = rem != 0 ? _words(rem, cls, compound) : '';
    String word;
    if (q == 1) {
      word = g.oneWord;
    } else {
      // A multiplier with hundreds and a smaller part repeats the noun:
      // 218,000 is "ibihumbi amajana abiri n'ibihumbi cumi n'umunani".
      final h = q ~/ 100;
      final r = q % 100;
      final mults = (h != 0 && r > 0 && r < 20) ? [h * 100, r] : [q];
      word = _join([for (final m in mults) '${g.noun} ${_below1000(m, g.cls, true)}']);
      if (rest.isNotEmpty) {
        final last = mults.last;
        if (last % 100 == 0 && rem >= 20 && rem <= 99) {
          // Hundreds then tens: "mirongo" is dropped and the tens digit keeps
          // its agreeing form. 200,030 is "ibihumbi amajana abiri n'itatu".
          final t = rem ~/ 10;
          final u = rem % 10;
          var tens = t == 7 ? 'irindwi' : _tens[t]!; // "indwi" is seven
          if (u != 0) tens = _join([tens, _unit(u, cls, compound)]);
          final h9 = last ~/ 100;
          if (h9 == 9) {
            final cut = _unit(9, 6, true).length;
            word = word.substring(0, word.length - cut) + 'cenda';
          }
          return _join([word, tens]);
        }
        // 29,000 "ibihumbi mirongo ibiri n'icenda" vs 20,009 "... na cenda"; 200,009
        // is "... amajana abiri na cenda" because "n'icenda" there would be 90.
        if ((last % 100 >= 20 && last % 100 <= 90 && last % 10 == 0 && (rem == 8 || rem == 9)) ||
            (last % 100 == 0 && rem == 9)) {
          rest = rem == 8 ? 'munani' : 'cenda';
        }
        // Anything still readable two ways gets a comma.
        final firstRest = rest.split(' ')[0];
        if (last % 100 == 0 && _tensRev.containsKey(firstRest) && firstRest != 'indwi') {
          word += ',';
        }
        final mult = _below1000(last, g.cls, true);
        final toks = _tokenize('$mult $rest');
        final allowed = _groupNouns[g.noun]!.allowed!;
        if (_chunk(toks, 0, allowed, true)[1] != _tokenize(mult).length) {
          word += ',';
        }
      }
    }
    return rest.isNotEmpty ? _join([word, rest]) : word;
  }
  return _below1000(n, cls, compound);
}

String _classMsg(int cls, String need, List<int> options) {
  final kind = _prefix.containsKey(cls)
      ? 'a plural'
      : _one.containsKey(cls)
          ? 'a singular'
          : 'not a valid';
  return 'class $cls is $kind class; use one of ${options.join(', ')} for $need';
}

/// Spells [n] (0 <= n < 10^12) in Kirundi.
///
/// [cls] is an optional noun class (1 to 15): a singular class for exactly
/// one, a plural class for two or more. Throws [ArgumentError] on bad input.
String toWords(int n, {int? cls}) {
  if (n < -maxValue || n > maxValue) {
    throw ArgumentError.value(n, 'n', 'must be between -$maxValue and $maxValue');
  }
  if (n < 0) return 'haze ${toWords(-n, cls: cls)}';
  if (cls != null) {
    if (n == 1 && !_one.containsKey(cls)) {
      throw ArgumentError(_classMsg(cls, 'exactly one', singularClasses));
    }
    if (n >= 2 && !_prefix.containsKey(cls)) {
      throw ArgumentError(_classMsg(cls, 'two or more', pluralClasses));
    }
  }
  if (n == 0) return 'ubusa';
  return _words(n, cls, n > 1);
}

// ---------------------------------------------------------------- parsing

Map<String, int> _forms(int cls) => {
      for (final d in const [2, 3, 4, 5, 6]) _prefix[cls]! + _stem[d]!: d,
      _unit(7, cls, false): 7,
    };

const Map<String, int> _invariant = {'umunani': 8, 'icenda': 9};

final Map<String, int> _allUnits = {
  for (final e in _count.entries) e.value: e.key,
  for (final c in _prefix.keys) ..._forms(c),
  for (final w in _one.values) w: 1,
  // After "na" a separate 8 or 9 can drop its first vowel.
  'munani': 8,
  'cenda': 9,
  'irindwi': 7,
};
final Map<String, int> _hundUnits = {..._forms(6), 'munani': 8, 'cenda': 9, ..._invariant};
final Map<String, int> _thousandUnits = {..._forms(8), 'kimwe': 1, ..._invariant};
final Map<String, int> _millionUnits = {..._forms(10), 'imwe': 1, ..._invariant};
// "mirongo irindwi" is also in common use for 70; it is read but not produced.
final Map<String, int> _tensRev = {
  for (final e in _tens.entries) e.value: e.key,
  'irindwi': 7,
};

class _Noun {
  const _Noun(this.size, this.allowed);
  final int size;
  final Map<String, int>? allowed;
}

final Map<String, _Noun> _groupNouns = {
  'igihumbi': const _Noun(1000, null),
  'ibihumbi': _Noun(1000, _thousandUnits),
  'miliyoni': _Noun(1000000, _millionUnits),
  'miliyari': _Noun(1000000000, _millionUnits),
};

final RegExp _apostrophes = RegExp('[\u2019\u2018\u02bc\u02bb`\u00b4\u2032]');

List<String> _tokenize(String text) {
  final s = text.trim().toLowerCase().replaceAll(_apostrophes, "'").replaceAll(',', ' , ');
  final out = <String>[];
  for (var t in s.split(RegExp(r'\s+'))) {
    if (t.isEmpty || t == 'na' || t == "n'") continue;
    if (t.startsWith("n'")) t = t.substring(2);
    out.add(_unglue(t));
  }
  return out;
}

Set<String>? _known;

/// Undoes a join written without a space or apostrophe: "nabitanu" is
/// "na bitanu" and "nicenda" is "n'icenda".
String _unglue(String t) {
  final known = _known ??= {
    ..._allUnits.keys,
    ..._groupNouns.keys,
    ..._tensRev.keys,
    ..._denominatorLen.keys,
    'ijana', 'amajana', 'mirongo', 'cumi', 'icumi', 'ubusa', 'zeru', 'ibice', 'haze',
  };
  if (known.contains(t)) return t;
  if (t.startsWith('na') && known.contains(t.substring(2))) return t.substring(2);
  if (t.startsWith('n') && t.length > 1 && _vowels.contains(t[1]) && known.contains(t.substring(1))) {
    return t.substring(1);
  }
  return t;
}

/// Parses one number below 1000. Returns [value, nextIndex].
///
/// A multiplier is hundreds or a part below 100, never both.
List<int> _chunk(List<String> toks, int i, Map<String, int> allowed,
    [bool multiplier = false]) {
  var val = 0;
  var stage = 0;
  final n = toks.length;
  if (i < n && toks[i] == 'ijana') {
    val += 100;
    stage = 1;
    i += 1;
  } else if (i < n && toks[i] == 'amajana') {
    if (i + 1 >= n || !_hundUnits.containsKey(toks[i + 1])) {
      throw const FormatException("expected a number after 'amajana'");
    }
    val += 100 * _hundUnits[toks[i + 1]]!;
    stage = 1;
    i += 2;
  }
  if (multiplier && stage == 1 && !(i < n && toks[i] == 'mirongo')) return [val, i];
  if (stage < 2 && i < n) {
    final t = toks[i];
    if (t == 'mirongo') {
      if (i + 1 >= n || !_tensRev.containsKey(toks[i + 1])) {
        throw const FormatException("expected a tens digit after 'mirongo'");
      }
      val += 10 * _tensRev[toks[i + 1]]!;
      stage = 2;
      i += 2;
    } else if (t == 'icumi') {
      val += 10;
      stage = 4;
      i += 1;
      // "icumi na bitanu" is also said for 15.
      if (!multiplier && i < n && allowed.containsKey(toks[i])) {
        val += allowed[toks[i]]!;
        i += 1;
      }
    } else if (t == 'cumi') {
      if (i + 1 < n && allowed.containsKey(toks[i + 1])) {
        val += 10 + allowed[toks[i + 1]]!;
        stage = 4;
        i += 2;
      } else {
        // "cumi" alone is a common spoken form of "icumi" (10).
        val += 10;
        stage = 4;
        i += 1;
      }
    }
  }
  if (stage <= 2 && i < n && allowed.containsKey(toks[i])) {
    val += allowed[toks[i]]!;
    i += 1;
  }
  return [val, i];
}

/// Parses Kirundi number words back to an int.
///
/// Accepts the output of [toWords] for any noun class, in any case, with
/// `n'` or `na` joins and typographic apostrophes. Throws [FormatException].
int fromWords(String text) {
  final toks = _tokenize(text);
  if (toks.isEmpty) throw const FormatException('empty input');
  if (toks.length == 1 && (toks[0] == 'ubusa' || toks[0] == 'zeru')) return 0;
  if (toks[0] == 'haze') {
    if (toks.length < 2 || const ['haze', 'ubusa', 'zeru'].contains(toks[1])) {
      throw FormatException('haze must be followed by a number above zero', text);
    }
    return -fromWords(toks.sublist(1).join(' '));
  }
  var total = 0;
  var i = 0;
  var last = 1000000000000;
  final n = toks.length;
  while (i < n && _groupNouns.containsKey(toks[i])) {
    final noun = _groupNouns[toks[i]]!;
    i += 1;
    var mult = 1;
    if (noun.allowed != null) {
      final r = _chunk(toks, i, noun.allowed!, true);
      if (r[1] == i) {
        throw FormatException("expected a number after '${toks[i - 1]}'");
      }
      mult = r[0];
      i = r[1];
    }
    if (noun.size > last) throw const FormatException('groups out of order');
    last = noun.size;
    total += noun.size * mult;
    // After plain hundreds a bare tens digit is a tens count.
    if (noun.allowed != null &&
        mult % 100 == 0 &&
        i < n &&
        _tensRev.containsKey(toks[i]) &&
        toks[i] != 'indwi') {
      total += 10 * _tensRev[toks[i]]!;
      i += 1;
    }
    if (i < n && toks[i] == ',') i += 1;
  }
  final r = _chunk(toks, i, _allUnits);
  total += r[0];
  i = r[1];
  if (i < n) throw FormatException("cannot parse '${toks[i]}'");
  if (i == 0) throw FormatException("cannot parse '$text'");
  return total;
}

/// 1 -> "ifaranga rimwe", 2 -> "amafaranga abiri", 0 -> "nta mafaranga".
String moneyWords(int amount) {
  if (amount < 0) throw ArgumentError.value(amount, 'amount', 'must not be negative');
  if (amount == 0) return 'nta mafaranga';
  if (amount == 1) return 'ifaranga ${toWords(1, cls: 5)}';
  return 'amafaranga ${toWords(amount, cls: 6)}';
}

final RegExp _decimal = RegExp(r'^([0-9]+)\.([0-9]+)$');
const Map<int, String> _denominators = {2: 'ivyijana', 3: 'ivyigihumbi', 6: 'ivyumuliyoni', 9: 'ivyamiliyaridi'};
// 'ivyamiliyare' and 'ivyamiliyari' are also read, not written.
const Map<String, int> _denominatorLen = {'ivyijana': 2, 'ivyigihumbi': 3, 'ivyumuliyoni': 6, 'ivyamiliyaridi': 9, 'ivyamiliyare': 9, 'ivyamiliyari': 9};

/// A count of ibice (class 8); exactly one is kimwe (class 7).
String _ibice(int v) => toWords(v, cls: v == 1 ? 7 : 8);

/// A count of things: a final 1 is kimwe and a final 4 is bine. Plain counting
/// (rimwe, kane) is for the number on its own.
String _things(int n) {
  if (n == 1) return toWords(1, cls: 7);
  if (n > 1 && (n % 10 == 1 || n % 10 == 4)) return toWords(n, cls: 8);
  return toWords(n);
}

/// Spells a decimal such as "45.4".
///
/// No zero right after the point: whole part, n'ibice, then the digits after
/// the point as one class 8 number. Zeros right after the point with 2, 3 or
/// 6 digits in all use ivyijana, ivyigihumbi or ivyumuliyoni. Other lengths
/// read the zeros one by one as ubusa.
///
/// A leading "-" gives haze (minus): "-6.5" is "haze gatandatu n'ibice bitanu".
String decimalToWords(String text) {
  final t = text.trim();
  if (t.startsWith('-') || t.startsWith('\u2212')) {
    return 'haze ${_decimalUnsigned(t.substring(1))}';
  }
  return _decimalUnsigned(t);
}

String _decimalUnsigned(String text) {
  final m = _decimal.firstMatch(text.trim());
  if (m == null) {
    throw ArgumentError('expected digits, a point, then digits: "$text"');
  }
  final head = toWords(int.parse(m.group(1)!));
  final frac = m.group(2)!;
  final rest = frac.replaceFirst(RegExp(r'^0+'), '');
  final zeros = frac.length - rest.length;
  final ubusa = List.filled(zeros, 'ubusa').join(' ');
  if (zeros == 0) return "$head n'ibice ${_ibice(int.parse(frac))}";
  if (rest.isEmpty) return "$head n'ibice $ubusa";
  final tail = _ibice(int.parse(rest));
  final den = _denominators[frac.length];
  if (den != null) return "$head n'$den $tail";
  final last = int.parse(rest) == 1 ? 'rimwe' : tail;
  return "$head n'ibice $ubusa $last";
}

/// Inverse of [decimalToWords]; returns a string such as "45.4".
String decimalFromWords(String text) {
  var toks = _tokenize(text);
  final negative = toks.isNotEmpty && toks[0] == 'haze';
  if (negative) toks = toks.sublist(1);
  final k = toks.indexWhere((t) => t == 'ibice' || _denominatorLen.containsKey(t));
  if (k < 0) {
    throw FormatException(
        "expected n'ibice, n'ivyijana, n'ivyigihumbi or n'ivyumuliyoni", text);
  }
  final left = toks.sublist(0, k);
  final right = toks.sublist(k + 1);
  if (left.isEmpty || right.isEmpty) {
    throw FormatException('a number is needed on both sides of ${toks[k]}', text);
  }
  String frac;
  if (toks[k] == 'ibice') {
    var zeros = 0;
    while (zeros < right.length && right[zeros] == 'ubusa') {
      zeros++;
    }
    final rest = right.sublist(zeros);
    frac = '0' * zeros + (rest.isEmpty ? '' : fromWords(rest.join(' ')).toString());
  } else {
    final size = _denominatorLen[toks[k]]!;
    var limit = 1;
    for (var i = 1; i < size; i++) {
      limit *= 10;
    }
    final v = fromWords(right.join(' '));
    if (v < 1 || v >= limit) {
      throw FormatException('${toks[k]} takes a number from 1 to ${limit - 1}', text);
    }
    frac = v.toString().padLeft(size, '0');
  }
  return '${negative ? '-' : ''}${fromWords(left.join(' '))}.$frac';
}

final RegExp _fraction = RegExp('^([-\u2212]?)([0-9]+)/([0-9]+)\$');

/// Spells a fraction such as "13/454". The top is a class 8 count (kimwe for
/// one), then vya or vy' before the bottom, a counting number. 1/2 is
/// icakabiri and 1/3 icagatatu. A leading "-" gives haze.
String fractionToWords(String text) {
  final m = _fraction.firstMatch(text.trim());
  if (m == null) {
    throw ArgumentError('expected digits, a slash, then digits: "$text"');
  }
  final top = int.parse(m.group(2)!);
  final bottom = int.parse(m.group(3)!);
  if (bottom < 2) {
    throw ArgumentError('the bottom of a fraction must be at least 2: "$text"');
  }
  final low = _things(bottom);
  String body;
  if (top == 1 && (bottom == 2 || bottom == 3)) {
    body = 'ica$low';
  } else {
    final vowel = _vowels.contains(low[0]);
    final link = top == 1 ? (vowel ? "c'" : 'ca ') : (vowel ? "vy'" : 'vya ');
    body = '${_ibice(top)} $link$low';
  }
  return '${m.group(1)!.isNotEmpty ? 'haze ' : ''}$body';
}

/// Inverse of [fractionToWords]; returns a string such as "13/454".
String fractionFromWords(String text) {
  var toks = _tokenize(text);
  final negative = toks.isNotEmpty && toks[0] == 'haze';
  if (negative) toks = toks.sublist(1);
  if (toks.isEmpty) throw FormatException('empty input', text);
  _unglue('ubusa'); // makes sure the word list exists
  final known = _known!;
  final first = toks[0];
  List<String> left;
  List<String> right;
  if (first == 'ica' && toks.length > 1) {
    left = ['kimwe'];
    right = toks.sublist(1);
  } else if (first.startsWith('ica') && known.contains(first.substring(3))) {
    left = ['kimwe'];
    right = [first.substring(3), ...toks.sublist(1)];
  } else {
    final k = toks.indexWhere((t) =>
        t == 'ca' || t == 'vya' || t.startsWith("c'") || t.startsWith("vy'"));
    if (k < 0) {
      throw FormatException(
          "expected ca, vya, c' or vy' between the two parts", text);
    }
    final at = toks[k].indexOf("'");
    final glued = at < 0 ? '' : toks[k].substring(at + 1);
    left = toks.sublist(0, k);
    right = [if (glued.isNotEmpty) glued, ...toks.sublist(k + 1)];
  }
  if (left.isEmpty || right.isEmpty) {
    throw FormatException('a number is needed on both sides of the fraction', text);
  }
  final top = fromWords(left.join(' '));
  final bottom = fromWords(right.join(' '));
  if (bottom < 2) {
    throw FormatException('the bottom of a fraction must be at least 2', text);
  }
  return '${negative ? '-' : ''}$top/$bottom';
}

/// First, second, third: 1 is "ica mbere", 2 is "ica kabiri", then "ica" plus
/// the counting number.
String ordinalToWords(int n) {
  if (n < 1) throw ArgumentError('an ordinal starts at 1: $n');
  if (n == 1) return 'ica mbere';
  final body = n == 10 ? 'cumi' : toWords(n);
  return ('aeiou'.contains(body[0]) ? "ic'" : 'ica ') + body;
}

/// Inverse of [ordinalToWords]. Also reads glued spellings such as "icakabiri".
int ordinalFromWords(String text) {
  var toks = _tokenize(text);
  if (toks.isEmpty) throw FormatException('empty input', text);
  _unglue('ubusa'); // makes sure the word list exists
  final first = toks[0];
  if (first.startsWith("ic'") && first.length > 3) {
    toks = ['ica', first.substring(3), ...toks.sublist(1)];
  } else if (first != 'ica' &&
      first.startsWith('ica') &&
      (first.substring(3) == 'mbere' || _known!.contains(first.substring(3)))) {
    toks = ['ica', first.substring(3), ...toks.sublist(1)];
  }
  if (toks[0] != 'ica' || toks.length < 2) {
    throw FormatException('an ordinal starts with ica', text);
  }
  final rest = toks.sublist(1);
  if (rest.length == 1 && rest[0] == 'mbere') return 1;
  final v = fromWords(rest.join(' '));
  if (v < 2) throw FormatException('ica mbere is the first', text);
  return v;
}

// ------------------------------------------------------------------ dates

const List<String> months = [
  'Nzero', 'Ruhuhuma', 'Ntwarante', 'Ndamukiza', 'Rusama', 'Ruheshi',
  'Mukakaro', 'Myandagaro', 'Nyakanga', 'Gitugutu', 'Munyonyo', 'Kigarama',
];

/// Index 0 is Monday.
const List<String> weekdays = [
  'kuwa mbere', 'kuwa kabiri', 'kuwa gatatu', 'kuwa kane', 'kuwa gatanu',
  'kuwa gatandatu', 'ku wamungu',
];

const List<int> _t = [0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4];

bool isLeap(int year) => year % 4 == 0 && (year % 100 != 0 || year % 400 == 0);

int daysInMonth(int year, int month) {
  if (month < 1 || month > 12) {
    throw ArgumentError.value(month, 'month', 'must be 1 to 12');
  }
  if (month == 2) return isLeap(year) ? 29 : 28;
  return (month == 4 || month == 6 || month == 9 || month == 11) ? 30 : 31;
}

void _checkDate(int y, int m, int d) {
  if (y < 1) throw ArgumentError.value(y, 'year', 'must be 1 or later');
  if (d < 1 || d > daysInMonth(y, m)) {
    throw ArgumentError('invalid date $y-$m-$d');
  }
}

/// Day of week, Monday = 0 ... Sunday = 6.
int weekday(int year, int month, int day) {
  _checkDate(year, month, day);
  final y = month < 3 ? year - 1 : year;
  final sunday0 = (y + y ~/ 4 - y ~/ 100 + y ~/ 400 + _t[month - 1] + day) % 7;
  return (sunday0 + 6) % 7;
}

/// Kirundi name of a month, 1 = Nzero ... 12 = Kigarama.
String monthName(int month) {
  if (month < 1 || month > 12) {
    throw ArgumentError.value(month, 'month', 'must be 1 to 12');
  }
  return months[month - 1];
}

String weekdayName(int year, int month, int day) =>
    weekdays[weekday(year, month, day)];

/// Month number from a Kirundi month name (any case). Throws [FormatException].
int parseMonth(String name) {
  final key = fold(name);
  final i = months.indexWhere((m) => fold(m) == key);
  if (i < 0) throw FormatException("unknown month '$name'");
  return i + 1;
}

/// Formats a date. [style] is `'long'` ("Kuwa kane, 3 Kigarama 2026") or
/// `'short'` ("3 Kigarama 2026").
/// The pieces of a date, so they can be laid out in any order.
///
/// Keys: weekday, Weekday, day, month, month_number, year.
Map<String, Object> dateParts(int year, int month, int day) {
  _checkDate(year, month, day);
  final wd = weekdays[weekday(year, month, day)];
  return {
    'weekday': wd,
    'Weekday': '${wd[0].toUpperCase()}${wd.substring(1)}',
    'day': day,
    'month': months[month - 1],
    'month_number': month,
    'year': year,
  };
}

/// Formats a date. [style] is 'long' (Kuwa kane, 3 Kigarama 2026), 'short'
/// (3 Kigarama 2026), 'itariki' (Itariki 3 Kigarama 2026) or your own pattern
/// with {weekday}, {Weekday}, {day}, {month}, {month_number} and {year}.
String formatDate(int year, int month, int day, {String style = 'long'}) {
  final parts = dateParts(year, month, day);
  final core = '${parts['day']} ${parts['month']} ${parts['year']}';
  if (style == 'short') return core;
  if (style == 'itariki') return 'Itariki $core';
  if (style == 'long') return '${parts['Weekday']}, $core';
  if (style.contains('{')) {
    return style.replaceAllMapped(RegExp(r'\{(\w+)\}'), (m) {
      final key = m.group(1)!;
      if (!parts.containsKey(key)) {
        throw ArgumentError.value(
            style, 'style', 'unknown date field {$key}; use one of ${parts.keys.map((k) => '{$k}').join(', ')}');
      }
      return '${parts[key]}';
    });
  }
  throw ArgumentError.value(style, 'style',
      "must be 'long', 'short', 'itariki' or a pattern such as '{day} {month} {year}'");
}

/// [formatDate] for a [DateTime], using its own calendar day.
String formatDateTime(DateTime date, {String style = 'long'}) =>
    formatDate(date.year, date.month, date.day, style: style);

// ------------------------------------------------------------------- text

final RegExp _invisible = RegExp('[\u200b\u200c\u200d\u2060\ufeff\u00ad]');
final RegExp _space = RegExp('[\\s\u00a0\u2007\u202f]+');
final RegExp _word = RegExp("[\\p{L}\\p{N}]+(?:'[\\p{L}\\p{N}]+)*", unicode: true);
final RegExp _digits = RegExp('[0-9]+');

// Dart has no Unicode normalization built in, so the common Latin accents
// (French and Latin Extended-A) are handled with this table.
const Map<String, List<String>> _accents = {
  '\u0300': ['àèìòùÀÈÌÒÙ', 'aeiouAEIOU'],
  '\u0301': ['áéíóúýćńśźÁÉÍÓÚÝĆŃŚŹ', 'aeiouycnszAEIOUYCNSZ'],
  '\u0302': ['âêîôûĉŝŵŷÂÊÎÔÛ', 'aeioucswyAEIOU'],
  '\u0308': ['äëïöüÿÄËÏÖÜ', 'aeiouyAEIOU'],
  '\u0303': ['ãñõÃÑÕ', 'anoANO'],
  '\u0327': ['çÇşŞţŢ', 'cCsStT'],
  '\u030c': ['čšžřěďťňČŠŽŘĚĎŤŇ', 'cszredtnCSZREDTN'],
  '\u0304': ['āēīōūĀĒĪŌŪ', 'aeiouAEIOU'],
  '\u030a': ['åůÅŮ', 'auAU'],
};

final Map<String, String> _decompose = () {
  final out = <String, String>{};
  _accents.forEach((_, pair) {
    final composed = pair[0].runes.map(String.fromCharCode).toList();
    final bases = pair[1].runes.map(String.fromCharCode).toList();
    for (var i = 0; i < composed.length; i++) {
      out[composed[i]] = bases[i];
    }
  });
  return out;
}();

final Map<String, String> _compose = () {
  final out = <String, String>{};
  _accents.forEach((mark, pair) {
    final composed = pair[0].runes.map(String.fromCharCode).toList();
    final bases = pair[1].runes.map(String.fromCharCode).toList();
    for (var i = 0; i < composed.length; i++) {
      out['${bases[i]}$mark'] = composed[i];
    }
  });
  return out;
}();

final RegExp _combining = RegExp('[\u0300-\u036f]');
final RegExp _composable = RegExp('[A-Za-z][\u0300-\u036f]');

/// Canonical form: common accents composed, one apostrophe character, single
/// spaces, trimmed. Case is kept. Invisible characters are removed.
String normalize(String text) {
  var s = text.replaceAll(_invisible, '').replaceAll(_apostrophes, "'");
  s = s.replaceAllMapped(_composable, (m) => _compose[m[0]!] ?? m[0]!);
  return s.replaceAll(_space, ' ').trim();
}

/// Search key: [normalize], lower-case, drop accents and tone marks.
String fold(String text) {
  final lower = normalize(text).toLowerCase();
  final out = StringBuffer();
  for (final r in lower.runes) {
    final ch = String.fromCharCode(r);
    out.write(_decompose[ch] ?? ch);
  }
  return out.toString().replaceAll(_combining, '');
}

/// Splits into words, keeping the elision apostrophe on the left piece.
List<String> tokens(String text) {
  final out = <String>[];
  for (final m in _word.allMatches(normalize(text))) {
    final word = m[0]!;
    if (word.contains("'")) {
      final pieces = word.split("'");
      for (var i = 0; i < pieces.length - 1; i++) {
        out.add("${pieces[i]}'");
      }
      out.add(pieces.last);
    } else {
      out.add(word);
    }
  }
  return out;
}

/// Replaces each run of ASCII digits with Kirundi words (for speech output).
String expandNumbers(String text) => text.replaceAllMapped(_digits, (m) {
      final s = m[0]!;
      final t = s.replaceFirst(RegExp('^0+'), '');
      if (t.length > 12) return s;
      final n = t.isEmpty ? 0 : int.parse(t);
      return toWords(n);
    });
