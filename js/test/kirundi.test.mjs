import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import * as kt from "../kirundi.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const V = JSON.parse(readFileSync(join(here, "vectors.json"), "utf8"));

test("toWords matches vectors", () => {
  for (const c of V.toWords) assert.equal(kt.toWords(c.n, c.cls), c.words, JSON.stringify(c));
});

test("toWords errors", () => {
  for (const c of V.toWordsErrors) assert.throws(() => kt.toWords(c.n, c.cls), RangeError, JSON.stringify(c));
  for (const bad of [1.5, "1", null, NaN]) assert.throws(() => kt.toWords(bad), TypeError);
});

test("fromWords matches vectors", () => {
  for (const c of V.fromWords) assert.equal(kt.fromWords(c.words), c.n, c.words);
  for (const w of V.fromWordsErrors) assert.throws(() => kt.fromWords(w), RangeError, w);
});

test("round trip sweep", () => {
  for (let n = 0; n < 30000; n++) assert.equal(kt.fromWords(kt.toWords(n)), n);
  for (let q = 2; q < 200; q++) {
    for (const rem of [1, 2, 8, 9, 10, 11, 18, 19, 20, 21, 100, 108]) {
      for (const base of [1000, 1e6, 1e9]) {
        const n = q * base + rem;
        for (const cls of [null, 8, 2]) assert.equal(kt.fromWords(kt.toWords(n, cls)), n);
      }
    }
  }
  assert.equal(kt.fromWords(kt.toWords(kt.MAX_VALUE)), kt.MAX_VALUE);
});

test("decimals", () => {
  for (const c of V.decimals) {
    assert.equal(kt.decimalToWords(c.in), c.words);
    assert.equal(kt.decimalFromWords(c.words), c.in);
  }
  for (const c of V.decimalVariants) assert.equal(kt.decimalFromWords(c.words), c.out);
  for (const bad of V.decimalErrors) assert.throws(() => kt.decimalToWords(bad), RangeError);
});

test("ordinals", () => {
  for (const c of V.ordinals) {
    assert.equal(kt.ordinalToWords(c.in), c.words);
    assert.equal(kt.ordinalFromWords(c.words), c.in);
  }
  for (const c of V.ordinalVariants) assert.equal(kt.ordinalFromWords(c.words), c.out);
  for (const bad of V.ordinalErrors) assert.throws(() => kt.ordinalFromWords(bad), RangeError);
  assert.throws(() => kt.ordinalToWords(0), RangeError);
});

test("fractions", () => {
  for (const c of V.fractions) {
    assert.equal(kt.fractionToWords(c.in), c.words);
    assert.equal(kt.fractionFromWords(c.words), c.in);
  }
  for (const c of V.fractionVariants) assert.equal(kt.fractionFromWords(c.words), c.out);
  for (const bad of V.fractionErrors) assert.throws(() => kt.fractionToWords(bad), RangeError);
});

test("date patterns", () => {
  for (const c of V.datePatterns) {
    const [y, m, d] = c.ymd;
    assert.equal(kt.formatDate(y, m, d, c.pattern), c.out);
  }
  for (const bad of V.datePatternErrors) assert.throws(() => kt.formatDate(2026, 12, 3, bad), RangeError);
  assert.equal(kt.dateParts(2026, 12, 3).Weekday, "Kuwa kane");
});

test("money", () => {
  for (const c of V.money) assert.equal(kt.moneyWords(c.amount), c.words);
});

test("dates", () => {
  for (const c of V.dates) {
    const [y, m, d] = c.ymd;
    assert.equal(kt.weekday(y, m, d), c.weekday);
    assert.equal(kt.formatDate(y, m, d), c.long);
    assert.equal(kt.formatDate(y, m, d, "short"), c.short);
  }
  assert.equal(kt.formatDate(new Date(2026, 11, 3)), "Kuwa kane, 3 Kigarama 2026");
  for (const [y, m, d] of V.dateErrors) assert.throws(() => kt.formatDate(y, m, d), RangeError);
  assert.throws(() => kt.formatDate(2026, 12, 3, "medium"), RangeError);
});

test("weekday matches Date", () => {
  for (let t = Date.UTC(1900, 0, 1); t < Date.UTC(2101, 0, 1); t += 37 * 86400000) {
    const dt = new Date(t);
    const want = (dt.getUTCDay() + 6) % 7;
    assert.equal(kt.weekday(dt.getUTCFullYear(), dt.getUTCMonth() + 1, dt.getUTCDate()), want);
  }
});

test("months", () => {
  for (const c of V.months) {
    assert.equal(kt.monthName(c.month), c.name);
    assert.equal(kt.parseMonth(c.name), c.month);
  }
  for (const c of V.monthParse) assert.equal(kt.parseMonth(c.name), c.month);
  for (const n of V.monthParseErrors) assert.throws(() => kt.parseMonth(n), RangeError);
});

test("text tools", () => {
  for (const c of V.normalize) assert.equal(kt.normalize(c.in), c.out);
  for (const c of V.fold) assert.equal(kt.fold(c.in), c.out);
  for (const c of V.tokens) assert.deepEqual(kt.tokens(c.in), c.out);
  for (const c of V.expand) assert.equal(kt.expandNumbers(c.in), c.out);
});
