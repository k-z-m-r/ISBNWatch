/** @file Tests for `errorMessage`. */

import { expect, test } from "vitest";
import { errorMessage } from "../../src/lib/errors";
import { apiError } from "../fixtures";

test("gives the API's detail when it's a string", () => {
  expect(errorMessage(apiError("Book not found"))).toBe("Book not found");
});

test("gives the error's message when the detail isn't a string", () => {
  expect(errorMessage(apiError([{ msg: "bad" }]))).toBe("Request failed");
});

test("gives anything that isn't an Error as text", () => {
  expect(errorMessage("offline")).toBe("offline");
});
