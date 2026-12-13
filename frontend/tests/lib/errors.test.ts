/** @file Tests for `errorMessage`. */

import { AxiosError, type AxiosResponse } from "axios";
import { expect, test } from "vitest";
import { errorMessage } from "../../src/lib/errors";

/** An error like the API client throws for a response with this `detail`. */
function apiError(detail: unknown) {
  return new AxiosError("Request failed", undefined, undefined, null, {
    data: { detail },
  } as AxiosResponse);
}

test("gives the API's detail when it's a string", () => {
  expect(errorMessage(apiError("Book not found"))).toBe("Book not found");
});

test("gives the error's message when the detail isn't a string", () => {
  expect(errorMessage(apiError([{ msg: "bad" }]))).toBe("Request failed");
});

test("gives anything that isn't an Error as text", () => {
  expect(errorMessage("offline")).toBe("offline");
});
