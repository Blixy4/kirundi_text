export const VERSION: string;
export const MAX_VALUE: number;
export const PLURAL_CLASSES: readonly number[];
export const SINGULAR_CLASSES: readonly number[];
export const MONTHS: readonly string[];
export const WEEKDAYS: readonly string[];

/** Spell n (0 <= n < 10**12) in Kirundi. cls is an optional noun class 1 to 15. */
export function toWords(n: number, cls?: number | null): string;
/** Parse Kirundi number words back to an integer. Throws RangeError on bad input. */
export function fromWords(text: string): number;
/** "45.4" -> "mirongo ine na gatanu n'ibice bine". Throws RangeError on bad input. */
export function decimalToWords(text: string): string;
/** Inverse of decimalToWords; returns a string such as "45.4". */
export function decimalFromWords(text: string): string;
/** "13/454" -> "cumi na bitatu vy'amajana ane na mirongo itanu na kane". Throws RangeError on bad input. */
export function fractionToWords(text: string): string;
/** Inverse of fractionToWords; returns a string such as "13/454". */
export function fractionFromWords(text: string): string;
/** 1 -> "ifaranga rimwe", 2 -> "amafaranga abiri", 0 -> "nta mafaranga". */
export function moneyWords(amount: number): string;

export interface DateParts {
  weekday: string; Weekday: string; day: number;
  month: string; month_number: number; year: number;
}
/** The pieces of a date, to lay out in any order. */
export function dateParts(year: number, month: number, day: number): DateParts;
export function dateParts(date: Date): DateParts;

export function isLeap(year: number): boolean;
export function daysInMonth(year: number, month: number): number;
/** Day of week, Monday = 0 ... Sunday = 6. */
export function weekday(year: number, month: number, day: number): number;
export function monthName(month: number): string;
export function weekdayName(year: number, month: number, day: number): string;
export function parseMonth(name: string): number;
export type DateStyle = "long" | "short";
export function formatDate(date: Date, style?: DateStyle): string;
export function formatDate(year: number, month: number, day: number, style?: DateStyle): string;

export function normalize(text: string): string;
export function fold(text: string): string;
export function tokens(text: string): string[];
export function expandNumbers(text: string): string;
/** 1 is "ica mbere", 2 is "ica kabiri", then "ica" + the counting number. */
export function ordinalToWords(n: number): string;
/** Inverse of ordinalToWords. */
export function ordinalFromWords(text: string): number;
