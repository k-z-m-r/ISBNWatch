/** @file Turning errors from API calls into text to show. */

import { isAxiosError } from "axios";
import type { ValidationError } from "@/client/types.gen";

/** The `detail` the API sent with an error, such as "Book not found" or a 422's list of field errors. */
function errorDetail(error: unknown): unknown {
  return isAxiosError(error) ? error.response?.data?.detail : undefined;
}

/** Whether the API refused the request with a 4xx, such as "Book not found", so asking again won't help. */
export function isClientError(error: unknown): boolean {
  const status = isAxiosError(error) ? error.response?.status : undefined;
  return status !== undefined && status >= 400 && status < 500;
}

/** A 422's errors, one per field, or nothing if the error isn't a 422. */
export function validationErrors(
  error: unknown,
): ValidationError[] | undefined {
  const detail = errorDetail(error);
  return Array.isArray(detail) ? detail : undefined;
}

/**
 * The API's reason for an error, such as "Book not found". A 422's reason
 * names each field, as "isbn: ISBN must have 10 or 13 characters". Any other
 * error gives its own message.
 */
export function errorMessage(error: unknown): string {
  const detail = errorDetail(error);
  if (typeof detail === "string") {
    return detail;
  }
  // A 422 names the field each error belongs to last in its `loc`.
  const fields = validationErrors(error);
  if (fields !== undefined) {
    return fields.map(({ loc, msg }) => `${loc.at(-1)}: ${msg}`).join("; ");
  }
  return error instanceof Error ? error.message : String(error);
}
