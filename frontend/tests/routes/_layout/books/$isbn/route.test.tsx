/** @file Tests for the layout around a book's pages. */

import { screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { BooksService } from "@/client";
import { apiError, book, mockService, renderAt } from "../../../../fixtures";

test("selects the tab of the current page", async () => {
  mockService(BooksService, "readBook", book);
  renderAt(`/books/${book.isbn}/prices`);

  const prices = await screen.findByRole("tab", { name: "Prices" });

  expect(prices.getAttribute("aria-selected")).toBe("true");
});

test.each([
  // An invalid ISBN, or no book with it: there's no page.
  [422, "Page not found"],
  [404, "Page not found"],
  // Any other failure shows on the page.
  [500, "Backend down"],
])("a book that fails to load with a %i shows %s", async (status, text) => {
  vi.spyOn(BooksService, "readBook").mockRejectedValue(
    apiError("Backend down", status),
  );
  renderAt(`/books/${book.isbn}`);

  expect(await screen.findByText(text)).toBeDefined();
});
