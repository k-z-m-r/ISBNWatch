/** @file Tests for the page for adding a book. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test } from "vitest";
import { BooksService } from "@/client";
import { book, mockService, renderAt } from "../../../fixtures";

test("creating a book says so and goes to its page", async () => {
  mockService(BooksService, "createBook", book);
  mockService(BooksService, "readBook", book);
  const router = renderAt("/books/new");

  fireEvent.change(await screen.findByRole("textbox", { name: /ISBN/ }), {
    target: { value: book.isbn },
  });
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));

  await waitFor(() =>
    expect(router.state.location.pathname).toBe(`/books/${book.isbn}`),
  );
  expect(screen.getByText("Book added")).toBeDefined();
});

test("titles the page", async () => {
  renderAt("/books/new");

  await waitFor(() => expect(document.title).toBe("Add a book · ISBNWatch"));
});
