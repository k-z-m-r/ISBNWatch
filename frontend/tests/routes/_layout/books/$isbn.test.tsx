/** @file Tests for the book page. */

import { cleanup, screen } from "@testing-library/react";
import { AxiosError, type AxiosResponse } from "axios";
import { afterEach, expect, test, vi } from "vitest";
import { BooksService } from "../../../../src/client";
import { book, renderAt } from "../../../fixtures";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

/** Make `readBook` answer with `result`, or fail with it if it's an error. */
function mockReadBook(result: object) {
  const readBook = vi.spyOn(BooksService, "readBook");
  if (result instanceof Error) {
    readBook.mockRejectedValue(result);
  } else {
    readBook.mockResolvedValue({ data: result } as never);
  }
}

test("shows the book's info and cover", async () => {
  mockReadBook(book);
  renderAt(`/books/${book.isbn}`);

  const cover = await screen.findByRole("img", { name: "Cover of A Book" });

  expect(cover.getAttribute("src")).toBe(book.imageUrl);
  expect(screen.getByText("A Book")).toBeDefined();
  expect(screen.getByText("An Author")).toBeDefined();
  expect(screen.getByText(book.isbn)).toBeDefined();
});

test("shows no cover when the book has none", async () => {
  mockReadBook({ ...book, imageUrl: null });
  renderAt(`/books/${book.isbn}`);

  await screen.findByText("A Book");

  expect(screen.queryByRole("img")).toBeNull();
});

test("shows the API's reason when the book isn't found", async () => {
  mockReadBook(
    new AxiosError("Request failed", "ERR_BAD_REQUEST", undefined, undefined, {
      status: 404,
      data: { detail: "Book not found" },
    } as AxiosResponse),
  );
  renderAt(`/books/${book.isbn}`);

  expect(await screen.findByText("Book not found")).toBeDefined();
});
