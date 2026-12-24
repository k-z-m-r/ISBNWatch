/** @file Tests for the layout around a book's pages. */

import { screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { BooksService } from "@/client";
import { apiError, book, mockService, renderAt } from "../../../../fixtures";

test("selects the tab of the current page", async () => {
  mockService(BooksService, "readBook", book);
  renderAt(`/books/${book.isbn}/prices`);

  const prices = await screen.findByRole("tab", { name: "Prices" });

  expect(prices.getAttribute("aria-selected")).toBe("true");
});

test("titles the page with the book's title", async () => {
  mockService(BooksService, "readBook", book);
  renderAt(`/books/${book.isbn}/prices`);

  await waitFor(() => expect(document.title).toBe("A Book · ISBNWatch"));
});

test("a book that fails to load keeps the default title", async () => {
  vi.spyOn(BooksService, "readBook").mockRejectedValue(apiError("Down", 500));
  renderAt(`/books/${book.isbn}`);

  expect(await screen.findByText("Down")).toBeDefined();
  expect(document.title).toBe("ISBNWatch");
});

test("titles the not-found page for a book that doesn't exist", async () => {
  vi.spyOn(BooksService, "readBook").mockRejectedValue(apiError("Gone", 404));
  renderAt(`/books/${book.isbn}`);

  await waitFor(() => expect(document.title).toBe("Not found · ISBNWatch"));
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
