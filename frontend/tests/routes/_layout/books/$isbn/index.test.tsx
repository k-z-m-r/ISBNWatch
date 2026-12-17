/** @file Tests for the book's Info tab. */

import { fireEvent, screen, waitFor, within } from "@testing-library/react";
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

  // On the page, and in a toast.
  await waitFor(() =>
    expect(screen.getAllByText("Book not found")).toHaveLength(2),
  );
});

/** Open the book's delete dialog, and return it. */
async function openDeleteDialog() {
  fireEvent.click(await screen.findByRole("button", { name: "Delete" }));
  return screen.findByRole("alertdialog");
}

test("deleting the book, once confirmed, says so and goes to the books", async () => {
  mockService(BooksService, "readBook", book);
  mockService(BooksService, "deleteBook", { message: "Book deleted" });
  const router = renderAt(`/books/${book.isbn}`);

  const dialog = await openDeleteDialog();
  fireEvent.click(within(dialog).getByRole("button", { name: "Delete" }));

  await waitFor(() => expect(router.state.location.pathname).toBe("/books"));
  expect(screen.getByText("Deleted A Book")).toBeDefined();
  expect(BooksService.deleteBook).toHaveBeenCalledWith(
    expect.objectContaining({ path: { isbn: book.isbn } }),
  );
});

test("cancelling closes the dialog without deleting", async () => {
  mockService(BooksService, "readBook", book);
  mockService(BooksService, "deleteBook", { message: "Book deleted" });
  renderAt(`/books/${book.isbn}`);

  const dialog = await openDeleteDialog();
  fireEvent.click(within(dialog).getByRole("button", { name: "Cancel" }));

  // Chakra keeps closed content until its closing animation ends, which jsdom
  // never signals, so check the state it reports instead.
  await waitFor(() => expect(dialog.getAttribute("data-state")).toBe("closed"));
  expect(BooksService.deleteBook).not.toHaveBeenCalled();
});

test("toasts the API's reason when the book can't be deleted", async () => {
  mockService(BooksService, "readBook", book);
  vi.spyOn(BooksService, "deleteBook").mockRejectedValue(
    apiError("Book not found"),
  );
  renderAt(`/books/${book.isbn}`);

  const dialog = await openDeleteDialog();
  fireEvent.click(within(dialog).getByRole("button", { name: "Delete" }));

  expect(await screen.findByText("Book not found")).toBeDefined();
});
