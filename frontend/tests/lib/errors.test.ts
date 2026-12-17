/** @file Tests for `errorMessage` and `validationErrors`. */

import { expect, test } from "vitest";
import { errorMessage } from "@/lib/errors";
import { apiError } from "../fixtures";

test("gives the API's detail when it's a string", () => {
  expect(errorMessage(apiError("Book not found"))).toBe("Book not found");
});

test("names each field of a 422", () => {
  const error = apiError([
    { loc: ["body", "isbn"], msg: "Too short" },
    { loc: ["body", "title"], msg: "Missing" },
  ]);

  expect(errorMessage(error)).toBe("isbn: Too short; title: Missing");
});

test("gives the error's message when the API sent no detail", () => {
  expect(errorMessage(new Error("Network Error"))).toBe("Network Error");
});

test("gives anything that isn't an Error as text", () => {
  expect(errorMessage("offline")).toBe("offline");
});
