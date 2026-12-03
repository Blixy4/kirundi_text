// kirundi_text for JavaScript: numbers, dates and text tools for Kirundi.
// Zero dependencies. ES module. Mirrors the Python reference exactly; both are
// tested against the same tests/vectors.json.

export const VERSION = "1.0.0";
export const MAX_VALUE = 999999999999;

const VOWELS = "aeiou";

const COUNT = {
  1: "rimwe", 2: "kabiri", 3: "gatatu", 4: "kane", 5: "gatanu",
  6: "gatandatu", 7: "indwi", 8: "umunani", 9: "icenda",
};
const TENS = {
  2: "ibiri", 3: "itatu", 4: "ine", 5: "itanu", 6: "itandatu", 7: "indwi",
  8: "inani", 9: "icenda",
};
const ONE = {
  1: "umwe", 3: "umwe", 5: "rimwe", 7: "kimwe", 9: "imwe",
  11: "rumwe", 12: "kamwe", 14: "bumwe", 15: "kumwe",
};
const PLURAL_TO_SINGULAR = { 2: 1, 4: 3, 6: 5, 8: 7, 10: 9, 13: 12 };
const PREFIX = { 2: "ba", 4: "i", 6: "a", 8: "bi", 10: "zi", 13: "tu" };
const STEM = { 2: "biri", 3: "tatu", 4: "ne", 5: "tanu", 6: "tandatu", 7: "rindwi" };
// 7 is plain "indwi" for these classes and prefix + "rindwi" for the others.
const INDWI_CLASSES = [4, 6, 10];

export const PLURAL_CLASSES = Object.freeze(Object.keys(PREFIX).map(Number));
export const SINGULAR_CLASSES = Object.freeze(Object.keys(ONE).map(Number));

const has = (obj, key) => Object.prototype.hasOwnProperty.call(obj, key);
const isInt = (v) => typeof v === "number" && Number.isInteger(v);

function join(parts) {
  let out = parts[0];
  for (let i = 1; i < parts.length; i++) {
    const p = parts[i];
    out += (VOWELS.includes(p[0]) ? " n'" : " na ") + p;
  }
  return out;
}

function unit(d, cls, compound) {
  if (cls === null) return COUNT[d];
  if (d === 1) {
    if (has(ONE, cls)) return ONE[cls];
    if (compound && has(PLURAL_TO_SINGULAR, cls)) return ONE[PLURAL_TO_SINGULAR[cls]];
    throw new RangeError(`class ${cls} cannot count exactly one`);
  }
  if (d === 8 || d === 9) return COUNT[d];
  if (!has(PREFIX, cls)) throw new RangeError(`class ${cls} is not a plural class`);
  if (d === 7 && INDWI_CLASSES.includes(cls)) return COUNT[7];
  return PREFIX[cls] + STEM[d];
}

function below1000(n, cls, compound) {
  const parts = [];
  const h = Math.floor(n / 100);
  const r = n % 100;
  if (h === 1) parts.push("ijana");
  else if (h > 1) parts.push("amajana " + unit(h, 6, true));
  if (r) {
    if (r === 10) parts.push("icumi");
    else if (r > 10 && r < 20) parts.push(join(["cumi", unit(r - 10, cls, compound)]));
    else if (r < 10) parts.push(unit(r, cls, compound));
    else {
      const t = Math.floor(r / 10);
      const u = r % 10;
      let s = "mirongo " + TENS[t];
      if (u) s = join([s, unit(u, cls, compound)]);
      parts.push(s);
    }
  }
  return join(parts);
}

const GROUPS = [
  [1e9, "miliyari imwe", "miliyari", 10],
  [1e6, "miliyoni imwe", "miliyoni", 10],
  [1000, "igihumbi", "ibihumbi", 8],
];

function words(n, cls, compound) {
  for (const [size, oneWord, noun, gcls] of GROUPS) {
    const q = Math.floor(n / size);
    if (!q) continue;
    const rem = n % size;
    let rest = rem ? words(rem, cls, compound) : "";
    let word;
    if (q === 1) {
      word = oneWord;
    } else {
      // A multiplier with hundreds and a smaller part repeats the noun:
      // 218,000 is "ibihumbi amajana abiri n'ibihumbi cumi n'umunani".
      const h = Math.floor(q / 100);
      const r = q % 100;
      const mults = h && r > 0 && r < 20 ? [h * 100, r] : [q];
      word = join(mults.map((m) => noun + " " + below1000(m, gcls, true)));
      if (rest) {
        const last = mults[mults.length - 1];
        if (last % 100 === 0 && rem >= 20 && rem <= 99) {
          // Hundreds then tens: "mirongo" is dropped and the tens digit keeps
          // its agreeing form. 200,030 is "ibihumbi amajana abiri n'itatu".
          const t = Math.floor(rem / 10);
          const u = rem % 10;
          let tens = t === 7 ? "irindwi" : TENS[t]; // "indwi" is seven
          if (u) tens = join([tens, unit(u, cls, compound)]);
          const h9 = last / 100;
          if (h9 === 9) word = word.slice(0, word.length - unit(9, 6, true).length) + "cenda";
          return join([word, tens]);
        }
        // 29,000 "ibihumbi mirongo ibiri n'icenda" vs 20,009 "... na cenda"; 200,009
        // is "... amajana abiri na cenda" because "n'icenda" there would be 90.
        if ((last % 100 >= 20 && last % 100 <= 90 && last % 10 === 0 && (rem === 8 || rem === 9)) ||
            (last % 100 === 0 && rem === 9)) {
          rest = rem === 8 ? "munani" : "cenda";
        }
        // Anything still readable two ways gets a comma.
        const firstRest = rest.split(" ")[0];
        if (last % 100 === 0 && has(TENS_REV, firstRest) && firstRest !== "indwi") word += ",";
        const mult = below1000(last, gcls, true);
        const toks = tokenize(mult + " " + rest);
        if (chunk(toks, 0, GROUP_NOUNS[noun][1], true)[1] !== tokenize(mult).length) word += ",";
      }
    }
    return rest ? join([word, rest]) : word;
  }
  return below1000(n, cls, compound);
}

function classMsg(cls, need, options) {
  const kind = has(PREFIX, cls) ? "a plural" : has(ONE, cls) ? "a singular" : "not a valid";
  return `class ${cls} is ${kind} class; use one of ${options.join(", ")} for ${need}`;
}

/** Spell n (0 <= n < 10**12) in Kirundi. cls is an optional noun class 1 to 15. */
export function toWords(n, cls = null) {
  if (typeof n !== "number" || !Number.isInteger(n)) throw new TypeError("n must be an integer");
  if (n < -MAX_VALUE || n > MAX_VALUE) throw new RangeError(`n must be between -${MAX_VALUE} and ${MAX_VALUE}`);
  if (n < 0) return "haze " + toWords(-n, cls);
  if (cls !== null && cls !== undefined) {
    if (!isInt(cls)) throw new TypeError("cls must be an integer or null");
    if (n === 1 && !has(ONE, cls)) throw new RangeError(classMsg(cls, "exactly one", SINGULAR_CLASSES));
    if (n >= 2 && !has(PREFIX, cls)) throw new RangeError(classMsg(cls, "two or more", PLURAL_CLASSES));
  } else {
    cls = null;
  }
  if (n === 0) return "ubusa";
  return words(n, cls, n > 1);
}

// ---------------------------------------------------------------- parsing

const forms = (cls) => {
  const out = {};
  for (const d of [2, 3, 4, 5, 6]) out[PREFIX[cls] + STEM[d]] = d;
  out[unit(7, cls, false)] = 7;
  return out;
};
const INVARIANT = { umunani: 8, icenda: 9 };
const ALL_UNITS = {};
for (const [d, w] of Object.entries(COUNT)) ALL_UNITS[w] = Number(d);
for (const c of Object.keys(PREFIX)) Object.assign(ALL_UNITS, forms(Number(c)));
for (const w of Object.values(ONE)) ALL_UNITS[w] = 1;
// After "na" a separate 8 or 9 can drop its first vowel: "... mirongo ibiri na cenda".
ALL_UNITS.munani = 8;
ALL_UNITS.cenda = 9;
const HUND_UNITS = { ...forms(6), munani: 8, cenda: 9, ...INVARIANT };
const THOUSAND_UNITS = { ...forms(8), kimwe: 1, ...INVARIANT };
const MILLION_UNITS = { ...forms(10), imwe: 1, ...INVARIANT };
const TENS_REV = {};
for (const [d, w] of Object.entries(TENS)) TENS_REV[w] = Number(d);
// "mirongo irindwi" is also in common use for 70; it is read but not produced.
TENS_REV.irindwi = 7;
ALL_UNITS.irindwi = 7;
const GROUP_NOUNS = {
  igihumbi: [1000, null],
  ibihumbi: [1000, THOUSAND_UNITS],
  miliyoni: [1e6, MILLION_UNITS],
  miliyari: [1e9, MILLION_UNITS],
};

const APOSTROPHES = /[\u2019\u2018\u02bc\u02bb`\u00b4\u2032]/g;

function tokenize(text) {
  const s = text.trim().toLowerCase().replace(APOSTROPHES, "'").replace(/,/g, " , ");
  const out = [];
  for (let t of s.split(/\s+/)) {
    if (!t || t === "na" || t === "n'") continue;
    if (t.startsWith("n'")) t = t.slice(2);
    out.push(unglue(t));
  }
  return out;
}

let KNOWN = null;

// Undo a join written without a space or apostrophe: "nabitanu" is "na bitanu"
// and "nicenda" is "n'icenda".
function unglue(t) {
  if (KNOWN === null) {
    KNOWN = new Set([
      ...Object.keys(ALL_UNITS), ...Object.keys(GROUP_NOUNS), ...Object.keys(TENS_REV),
      ...Object.keys(DENOMINATOR_LEN),
      "ijana", "amajana", "mirongo", "cumi", "icumi", "ubusa", "zeru", "ibice", "haze",
    ]);
  }
  if (KNOWN.has(t)) return t;
  if (t.startsWith("na") && KNOWN.has(t.slice(2))) return t.slice(2);
  if (t.startsWith("n") && VOWELS.includes(t[1] ?? "x") && KNOWN.has(t.slice(1))) return t.slice(1);
  return t;
}

// A multiplier is hundreds or a part below 100, never both.
function chunk(toks, i, allowed, multiplier = false) {
  let val = 0;
  let stage = 0;
  const n = toks.length;
  if (i < n && toks[i] === "ijana") {
    val += 100; stage = 1; i += 1;
  } else if (i < n && toks[i] === "amajana") {
    if (i + 1 >= n || !has(HUND_UNITS, toks[i + 1])) {
      throw new RangeError("expected a number after 'amajana'");
    }
    val += 100 * HUND_UNITS[toks[i + 1]]; stage = 1; i += 2;
  }
  if (multiplier && stage === 1 && !(i < n && toks[i] === "mirongo")) return [val, i];
  if (stage < 2 && i < n) {
    const t = toks[i];
    if (t === "mirongo") {
      if (i + 1 >= n || !has(TENS_REV, toks[i + 1])) {
        throw new RangeError("expected a tens digit after 'mirongo'");
      }
      val += 10 * TENS_REV[toks[i + 1]]; stage = 2; i += 2;
    } else if (t === "icumi") {
      val += 10; stage = 4; i += 1;
      // "icumi na bitanu" is also said for 15.
      if (!multiplier && i < n && has(allowed, toks[i])) { val += allowed[toks[i]]; i += 1; }
    } else if (t === "cumi") {
      if (i + 1 < n && has(allowed, toks[i + 1])) {
        val += 10 + allowed[toks[i + 1]]; stage = 4; i += 2;
      } else {
        // "cumi" alone is a common spoken form of "icumi" (10).
        val += 10; stage = 4; i += 1;
      }
    }
  }
  if (stage <= 2 && i < n && has(allowed, toks[i])) {
    val += allowed[toks[i]]; i += 1;
  }
  return [val, i];
}

/** Parse Kirundi number words back to an integer. Throws RangeError on bad input. */
export function fromWords(text) {
  if (typeof text !== "string") throw new TypeError("text must be a string");
  const toks = tokenize(text);
  if (!toks.length) throw new RangeError("empty input");
  if (toks.length === 1 && (toks[0] === "ubusa" || toks[0] === "zeru")) return 0;
  if (toks[0] === "haze") {
    if (toks.length < 2 || ["haze", "ubusa", "zeru"].includes(toks[1])) {
      throw new RangeError("haze must be followed by a number above zero");
    }
    return -fromWords(toks.slice(1).join(" "));
  }
  let total = 0;
  let i = 0;
  let last = 1e12;
  const n = toks.length;
  while (i < n && has(GROUP_NOUNS, toks[i])) {
    const [size, allowed] = GROUP_NOUNS[toks[i]];
    i += 1;
    let mult = 1;
    if (allowed !== null) {
      const [m, j] = chunk(toks, i, allowed, true);
      if (j === i) throw new RangeError(`expected a number after '${toks[i - 1]}'`);
      mult = m;
      i = j;
    }
    if (size > last) throw new RangeError("groups out of order");
    last = size;
    total += size * mult;
    // After plain hundreds a bare tens digit is a tens count.
    if (allowed !== null && mult % 100 === 0 && i < n && has(TENS_REV, toks[i]) && toks[i] !== "indwi") {
      total += 10 * TENS_REV[toks[i]];
      i += 1;
    }
    if (i < n && toks[i] === ",") i += 1;
  }
  const [rest, j] = chunk(toks, i, ALL_UNITS);
  total += rest;
  i = j;
  if (i < n) throw new RangeError(`cannot parse '${toks[i]}'`);
  if (i === 0) throw new RangeError(`cannot parse '${text}'`);
  return total;
}

/** 1 -> "ifaranga rimwe", 2 -> "amafaranga abiri", 0 -> "nta mafaranga". */
export function moneyWords(amount) {
  if (typeof amount !== "number" || !Number.isInteger(amount)) {
    throw new TypeError("amount must be an integer");
  }
  if (amount < 0) throw new RangeError("amount must not be negative");
  if (amount === 0) return "nta mafaranga";
  if (amount === 1) return "ifaranga " + toWords(1, 5);
  return "amafaranga " + toWords(amount, 6);
}

const DECIMAL = /^([0-9]+)\.([0-9]+)$/;
const DENOMINATORS = { 2: "ivyijana", 3: "ivyigihumbi", 6: "ivyumuliyoni", 9: "ivyamiliyaridi" };
// "ivyamiliyare" and "ivyamiliyari" are also read, not written.
const DENOMINATOR_LEN = { ivyijana: 2, ivyigihumbi: 3, ivyumuliyoni: 6, ivyamiliyaridi: 9, ivyamiliyare: 9, ivyamiliyari: 9 };

// A count of ibice (class 8); exactly one is kimwe (class 7).
const ibice = (v) => toWords(v, v === 1 ? 7 : 8);

// A count of things: a final 1 is kimwe and a final 4 is bine. Plain counting
// (rimwe, kane) is for the number on its own.
function things(n) {
  if (n === 1) return toWords(1, 7);
  if (n > 1 && (n % 10 === 1 || n % 10 === 4)) return toWords(n, 8);
  return toWords(n);
}

// "-6.5" gives "haze gatandatu n'ibice bitanu" (haze = minus).
export function decimalToWords(text) {
  if (typeof text !== "string") throw new TypeError("text must be a string");
  const t = text.trim();
  if (t[0] === "-" || t[0] === "\u2212") return "haze " + decimalUnsigned(t.slice(1));
  return decimalUnsigned(t);
}

function decimalUnsigned(text) {
  const m = DECIMAL.exec(text.trim());
  if (!m) throw new RangeError("expected digits, a point, then digits: " + JSON.stringify(text));
  const head = toWords(Number(m[1]));
  const frac = m[2];
  const zeros = frac.length - frac.replace(/^0+/, "").length;
  const rest = frac.slice(zeros);
  if (zeros === 0) return head + " n'ibice " + ibice(Number(frac));
  if (!rest) return head + " n'ibice " + Array(zeros).fill("ubusa").join(" ");
  if (DENOMINATORS[frac.length]) {
    return head + " n'" + DENOMINATORS[frac.length] + " " + ibice(Number(rest));
  }
  const last = Number(rest) === 1 ? "rimwe" : ibice(Number(rest));
  return head + " n'ibice " + Array(zeros).fill("ubusa").join(" ") + " " + last;
}

export function decimalFromWords(text) {
  if (typeof text !== "string") throw new TypeError("text must be a string");
  let toks = tokenize(text);
  const negative = toks[0] === "haze";
  if (negative) toks = toks.slice(1);
  const k = toks.findIndex((t) => t === "ibice" || Object.hasOwn(DENOMINATOR_LEN, t));
  if (k < 0) {
    throw new RangeError("expected n'ibice, n'ivyijana, n'ivyigihumbi or n'ivyumuliyoni: " + JSON.stringify(text));
  }
  const left = toks.slice(0, k);
  const right = toks.slice(k + 1);
  if (!left.length || !right.length) throw new RangeError("a number is needed on both sides of " + toks[k]);
  let frac;
  if (toks[k] === "ibice") {
    let zeros = 0;
    while (zeros < right.length && right[zeros] === "ubusa") zeros++;
    const rest = right.slice(zeros);
    frac = "0".repeat(zeros) + (rest.length ? String(fromWords(rest.join(" "))) : "");
  } else {
    const size = DENOMINATOR_LEN[toks[k]];
    const v = fromWords(right.join(" "));
    if (!(v >= 1 && v < 10 ** (size - 1))) {
      throw new RangeError(toks[k] + " takes a number from 1 to " + (10 ** (size - 1) - 1));
    }
    frac = String(v).padStart(size, "0");
  }
  return (negative ? "-" : "") + fromWords(left.join(" ")) + "." + frac;
}

const FRACTION = /^([-\u2212]?)([0-9]+)\/([0-9]+)$/;

// "13/454" gives "cumi na bitatu vy'amajana ane na mirongo itanu na kane";
// 1/2 is "icakabiri", 1/3 "icagatatu", -4/5 "haze bine vya gatanu".
export function fractionToWords(text) {
  if (typeof text !== "string") throw new TypeError("text must be a string");
  const m = FRACTION.exec(text.trim());
  if (!m) throw new RangeError("expected digits, a slash, then digits: " + JSON.stringify(text));
  const top = Number(m[2]);
  const bottom = Number(m[3]);
  if (bottom < 2) throw new RangeError("the bottom of a fraction must be at least 2: " + JSON.stringify(text));
  const low = things(bottom);
  let body;
  if (top === 1 && (bottom === 2 || bottom === 3)) {
    body = "ica" + low;
  } else {
    const vowel = VOWELS.includes(low[0]);
    const link = top === 1 ? (vowel ? "c'" : "ca ") : (vowel ? "vy'" : "vya ");
    body = ibice(top) + " " + link + low;
  }
  return (m[1] ? "haze " : "") + body;
}

export function fractionFromWords(text) {
  if (typeof text !== "string") throw new TypeError("text must be a string");
  let toks = tokenize(text);
  const negative = toks[0] === "haze";
  if (negative) toks = toks.slice(1);
  if (!toks.length) throw new RangeError("empty input");
  unglue("ubusa"); // makes sure the word list exists
  const first = toks[0];
  let left;
  let right;
  if (first === "ica" && toks.length > 1) {
    left = ["kimwe"]; right = toks.slice(1);
  } else if (first.startsWith("ica") && KNOWN.has(first.slice(3))) {
    left = ["kimwe"]; right = [first.slice(3), ...toks.slice(1)];
  } else {
    const k = toks.findIndex((t) => t === "ca" || t === "vya" || t.startsWith("c'") || t.startsWith("vy'"));
    if (k < 0) throw new RangeError("expected ca, vya, c' or vy' between the two parts: " + JSON.stringify(text));
    const at = toks[k].indexOf("'");
    const glued = at < 0 ? "" : toks[k].slice(at + 1);
    left = toks.slice(0, k);
    right = (glued ? [glued] : []).concat(toks.slice(k + 1));
  }
  if (!left.length || !right.length) throw new RangeError("a number is needed on both sides of the fraction");
  const top = fromWords(left.join(" "));
  const bottom = fromWords(right.join(" "));
  if (bottom < 2) throw new RangeError("the bottom of a fraction must be at least 2");
  return (negative ? "-" : "") + top + "/" + bottom;
}


/** First, second, third: 1 is "ica mbere", 2 is "ica kabiri", then "ica" + count. */
export function ordinalToWords(n) {
  if (!Number.isInteger(n)) throw new TypeError("n must be an integer");
  if (n < 1) throw new RangeError("an ordinal starts at 1: " + n);
  if (n === 1) return "ica mbere";
  const body = n === 10 ? "cumi" : toWords(n);
  return ("aeiou".includes(body[0]) ? "ic'" : "ica ") + body;
}

/** Inverse of ordinalToWords. Also reads glued spellings such as "icakabiri". */
export function ordinalFromWords(text) {
  if (typeof text !== "string") throw new TypeError("text must be a string");
  let toks = tokenize(text);
  if (!toks.length) throw new RangeError("empty input");
  unglue("ubusa"); // makes sure the word list exists
  const first = toks[0];
  if (first.startsWith("ic'") && first.length > 3) {
    toks = ["ica", first.slice(3), ...toks.slice(1)];
  } else if (first !== "ica" && first.startsWith("ica") && (first.slice(3) === "mbere" || KNOWN.has(first.slice(3)))) {
    toks = ["ica", first.slice(3), ...toks.slice(1)];
  }
  if (toks[0] !== "ica" || toks.length < 2) throw new RangeError("an ordinal starts with ica: " + JSON.stringify(text));
  const rest = toks.slice(1);
  if (rest.length === 1 && rest[0] === "mbere") return 1;
  const v = fromWords(rest.join(" "));
  if (v < 2) throw new RangeError("ica mbere is the first: " + JSON.stringify(text));
  return v;
}

// ------------------------------------------------------------------ dates

export const MONTHS = Object.freeze([
  "Nzero", "Ruhuhuma", "Ntwarante", "Ndamukiza", "Rusama", "Ruheshi",
  "Mukakaro", "Myandagaro", "Nyakanga", "Gitugutu", "Munyonyo", "Kigarama",
]);
// Index 0 is Monday.
export const WEEKDAYS = Object.freeze([
  "kuwa mbere", "kuwa kabiri", "kuwa gatatu", "kuwa kane", "kuwa gatanu",
  "kuwa gatandatu", "ku wamungu",
]);
const T = [0, 3, 2, 5, 0, 3, 5, 1, 4, 6, 2, 4];

export const isLeap = (y) => y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0);

export function daysInMonth(year, month) {
  if (!isInt(month) || month < 1 || month > 12) throw new RangeError("month must be 1 to 12");
  if (month === 2) return isLeap(year) ? 29 : 28;
  return [4, 6, 9, 11].includes(month) ? 30 : 31;
}

function checkDate(y, m, d) {
  for (const v of [y, m, d]) {
    if (!isInt(v)) throw new TypeError("year, month and day must be integers");
  }
  if (y < 1) throw new RangeError("year must be 1 or later");
  if (d < 1 || d > daysInMonth(y, m)) throw new RangeError(`invalid date ${y}-${m}-${d}`);
}

/** Day of week, Monday = 0 ... Sunday = 6. */
export function weekday(year, month, day) {
  checkDate(year, month, day);
  const y = year - (month < 3 ? 1 : 0);
  const sunday0 = (y + Math.floor(y / 4) - Math.floor(y / 100) + Math.floor(y / 400) + T[month - 1] + day) % 7;
  return (sunday0 + 6) % 7;
}

export function monthName(month) {
  if (!isInt(month) || month < 1 || month > 12) throw new RangeError("month must be an integer from 1 to 12");
  return MONTHS[month - 1];
}

export const weekdayName = (y, m, d) => WEEKDAYS[weekday(y, m, d)];

const foldMarks = (s) => s.normalize("NFD").replace(/\p{M}/gu, "");
const MONTH_KEYS = {};
MONTHS.forEach((m, i) => { MONTH_KEYS[foldMarks(m.toLowerCase())] = i + 1; });

export function parseMonth(name) {
  const key = foldMarks(String(name).trim().toLowerCase());
  if (!has(MONTH_KEYS, key)) throw new RangeError(`unknown month '${name}'`);
  return MONTH_KEYS[key];
}

/**
 * formatDate(new Date(), style) or formatDate(y, m, d, style).
 * style is "long" ("Kuwa kane, 3 Kigarama 2026") or "short" ("3 Kigarama 2026").
 * A Date uses its local calendar day.
 */
export function dateParts(a, b, c) {
  let y, m, day;
  if (a instanceof Date) {
    y = a.getFullYear(); m = a.getMonth() + 1; day = a.getDate();
  } else {
    y = a; m = b; day = c;
  }
  checkDate(y, m, day);
  const wd = WEEKDAYS[weekday(y, m, day)];
  return {
    weekday: wd, Weekday: wd[0].toUpperCase() + wd.slice(1), day,
    month: MONTHS[m - 1], month_number: m, year: y,
  };
}

export function formatDate(a, b, c, d) {
  let parts, style;
  if (a instanceof Date) {
    parts = dateParts(a);
    style = b === undefined ? "long" : b;
  } else {
    parts = dateParts(a, b, c);
    style = d === undefined ? "long" : d;
  }
  const core = `${parts.day} ${parts.month} ${parts.year}`;
  if (style === "short") return core;
  if (style === "itariki") return "Itariki " + core;
  if (style === "long") return parts.Weekday + ", " + core;
  if (style.includes("{")) {
    return style.replace(/\{(\w+)\}/g, (_, key) => {
      if (!Object.hasOwn(parts, key)) {
        throw new RangeError(`unknown date field {${key}}; use one of ${Object.keys(parts).map((k) => "{" + k + "}").join(", ")}`);
      }
      return String(parts[key]);
    });
  }
  throw new RangeError("style must be 'long', 'short', 'itariki' or a pattern such as '{day} {month} {year}'");
}

// ------------------------------------------------------------------- text

const APOS_RE = /[\u2019\u2018\u02bc\u02bb`\u00b4\u2032]/g;
const INVISIBLE_RE = /[\u200b\u200c\u200d\u2060\ufeff\u00ad]/g;
const SPACE_RE = /[\s\u00a0\u2007\u202f]+/g;
const WORD_RE = /[\p{L}\p{N}]+(?:'[\p{L}\p{N}]+)*/gu;
const DIGITS_RE = /[0-9]+/g;

/** NFC, one apostrophe character, single spaces, trimmed. Case is kept. */
export function normalize(text) {
  return text.normalize("NFC").replace(INVISIBLE_RE, "").replace(APOS_RE, "'")
    .replace(SPACE_RE, " ").trim();
}

/** Search key: normalize, lower-case, drop accents and tone marks. */
export function fold(text) {
  return foldMarks(normalize(text).toLowerCase()).normalize("NFC");
}

/** Split into words, keeping the elision apostrophe on the left piece. */
export function tokens(text) {
  const out = [];
  for (const word of normalize(text).match(WORD_RE) || []) {
    if (word.includes("'")) {
      const pieces = word.split("'");
      for (let i = 0; i < pieces.length - 1; i++) out.push(pieces[i] + "'");
      out.push(pieces[pieces.length - 1]);
    } else {
      out.push(word);
    }
  }
  return out;
}

/** Replace each run of ASCII digits with Kirundi words (for speech output). */
export function expandNumbers(text) {
  return text.replace(DIGITS_RE, (m) => {
    const t = m.replace(/^0+/, "");
    return t.length > 12 ? m : toWords(t === "" ? 0 : Number(t));
  });
}
