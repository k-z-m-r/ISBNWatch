/** @file Turning errors from API calls into text to show. */

import { isAxiosError } from "axios";

/** The `detail` the API sent with an error, such as "Book not found" or a 422's list of field errors. */
export function errorDetail(error: unknown): unknown {
  return isAxiosError(error) ? error.response?.data?.detail : undefined;
}

/** The API's reason for an error, such as "Book not found", or else the error's own message. */
export function errorMessage(error: unknown): string {
  const detail = errorDetail(error);
  if (typeof detail === "string") {
    return detail;
  }
  return error instanceof Error ? error.message : String(error);
}
