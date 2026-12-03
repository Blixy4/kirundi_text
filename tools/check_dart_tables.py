#!/usr/bin/env python3
"""Check the accent table in dart/lib/kirundi_text.dart against Python's Unicode data.

Dart has no built-in Unicode normalization, so the Dart port carries a table.
This fails if any entry is not a true NFD decomposition.
"""
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(ROOT, "dart", "lib", "kirundi_text.dart"), encoding="utf-8").read()
block = src[src.index("const Map<String, List<String>> _accents"):src.index("final Map<String, String> _decompose")]
rows = re.findall(r"'\\u([0-9a-fA-F]{4})': \['([^']*)', '([^']*)'\]", block)
if len(rows) != 9:
    sys.exit("expected 9 rows, found %d" % len(rows))
count = 0
for mark, comp, base in rows:
    if len(comp) != len(base):
        sys.exit("length mismatch for U+%s" % mark)
    for c, b in zip(comp, base):
        if unicodedata.normalize("NFD", c) != b + chr(int(mark, 16)):
            sys.exit("bad entry %r (base %r, mark U+%s)" % (c, b, mark))
        count += 1
print("accent table ok: %d entries" % count)
