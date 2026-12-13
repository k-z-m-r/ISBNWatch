/** @file Tests for the book page. */

import { screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { BooksService } from "../../../../src/client";
import { apiError, book, mockService, renderAt } from "../../../fixtures";

test("shows the book's info and cover", async () => {
  mockService(BooksService, "readBook", book);
  renderAt(`/books/${book.isbn}`);

  const cover = await screen.findByRole("img", { name: "Cover of A Book" });

  expect(cover.getAttribute("src")).toBe(book.imageUrl);
  expect(screen.getByText("A Book")).toBeDefined();
  expect(screen.getByText("An Author")).toBeDefined();
  expect(screen.getByText(book.isbn)).toBeDefined();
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
