/** @file Turning errors from API calls into text to show. */

import { isAxiosError } from "axios";

/** The API's reason for an error, such as "Book not found", or else the error's own message. */
export function errorMessage(error: unknown): string {
  const detail: unknown = isAxiosError(error)
    ? error.response?.data?.detail
    : undefined;
  if (typeof detail === "string") {
    return detail;
  }
  return error instanceof Error ? error.message : String(error);
}
