/** @file Tests for `formatValue`. */

import { expect, test } from "vitest";
import { formatValue } from "../../src/lib/format";

test("shows missing values as blanks", () => {
  expect(formatValue(null)).toBe("");
  expect(formatValue(undefined)).toBe("");
});

test("joins lists with commas", () => {
  expect(formatValue(["a", 1])).toBe("a, 1");
});

test("shows objects as JSON", () => {
  expect(formatValue({ x: 1 })).toBe('{"x":1}');
});

test("shows anything else as text", () => {
  expect(formatValue(42)).toBe("42");
});
