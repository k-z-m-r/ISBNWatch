/** @file Tests for the book's Info tab. */

import { fireEvent, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { BooksService } from "@/client";
import { apiError, book, mockService, renderAt } from "../../../../fixtures";

test("shows the book's info and cover", async () => {
  mockService(BooksService, "readBook", book);
  renderAt(`/books/${book.isbn}`);

  const cover = await screen.findByAltText("Cover of A Book");

  expect(cover.getAttribute("src")).toBe(book.imageUrl);
  expect(screen.getByText("A Book")).toBeDefined();
  expect(screen.getByText("An Author")).toBeDefined();
  expect(screen.getByText(book.isbn)).toBeDefined();
});

test("holds the cover's place until it loads", async () => {
  mockService(BooksService, "readBook", book);
  renderAt(`/books/${book.isbn}`);
  const cover = await screen.findByAltText("Cover of A Book");
  const placeholder = cover.closest("[aria-busy]");

  expect(placeholder?.getAttribute("aria-busy")).toBe("true");
  fireEvent.load(cover);
  expect(placeholder?.getAttribute("aria-busy")).toBe("false");
});

test("stops holding the cover's place when it can't load", async () => {
  mockService(BooksService, "readBook", book);
  renderAt(`/books/${book.isbn}`);
  const cover = await screen.findByAltText("Cover of A Book");

  fireEvent.error(cover);

  expect(cover.closest("[aria-busy]")?.getAttribute("aria-busy")).toBe("false");
});

test("shows no cover when the book has none", async () => {
  mockService(BooksService, "readBook", { ...book, imageUrl: null });
  renderAt(`/books/${book.isbn}`);

  await screen.findByText("A Book");

  expect(screen.queryByRole("img")).toBeNull();
});

test("shows the API's reason when the book isn't found", async () => {
  vi.spyOn(BooksService, "readBook").mockRejectedValue(
    apiError("Book not found"),
  );
  renderAt(`/books/${book.isbn}`);

  expect(await screen.findByText("Book not found")).toBeDefined();
});
