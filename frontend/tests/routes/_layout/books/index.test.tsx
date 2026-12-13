/** @file Tests for the books page. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test } from "vitest";
import { BooksService } from "../../../../src/client";
import { book, mockService, renderAt } from "../../../fixtures";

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
  mockService(BooksService, "readBooks", { count: 1, items: [book] });
  mockService(BooksService, "readBook", book);
  const router = renderAt("/books");

  fireEvent.click(await screen.findByText("A Book"));

  await waitFor(() =>
    expect(router.state.location.pathname).toBe(`/books/${book.isbn}`),
  );
});

test("changing the page puts it in the URL", async () => {
  mockService(BooksService, "readBooks", { count: 21, items: [book] });
  const router = renderAt("/books");

  fireEvent.click(await screen.findByRole("button", { name: "Next page" }));

  await waitFor(() =>
    expect(router.state.location.search).toEqual({ page: 2 }),
  );
});
