/** @file Tests for the books page. */

import { cleanup, fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { BooksService } from "../../../../src/client";
import { book, renderAt } from "../../../fixtures";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

/** Make `readBooks` answer with the dummy book, out of `count` books. */
function mockReadBooks(count: number) {
  vi.spyOn(BooksService, "readBooks").mockResolvedValue({
    data: { count, items: [book] },
  } as never);
}

test("shows the Books and Create tabs, with Books selected", async () => {
  renderAt("/books");

  const books = await screen.findByRole("tab", { name: "Books" });

  expect(books.getAttribute("aria-selected")).toBe("true");
  expect(screen.getByRole("tab", { name: "Create" })).toBeDefined();
});

test("the Create tab shows the form to add a book", async () => {
  renderAt("/books");

  fireEvent.click(await screen.findByRole("tab", { name: "Create" }));

  expect(await screen.findByRole("textbox", { name: /ISBN/ })).toBeDefined();
});

test("clicking a book goes to its page", async () => {
  mockReadBooks(1);
  vi.spyOn(BooksService, "readBook").mockResolvedValue({ data: book } as never);
  const router = renderAt("/books");

  fireEvent.click(await screen.findByText("A Book"));

  await waitFor(() =>
    expect(router.state.location.pathname).toBe(`/books/${book.isbn}`),
  );
});

test("changing the page puts it in the URL", async () => {
  mockReadBooks(21);
  const router = renderAt("/books");

  fireEvent.click(await screen.findByRole("button", { name: "Next page" }));

  await waitFor(() =>
    expect(router.state.location.search).toEqual({ page: 2 }),
  );
});
