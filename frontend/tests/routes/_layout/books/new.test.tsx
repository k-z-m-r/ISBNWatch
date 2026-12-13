/** @file Tests for the page for adding a book. */

import { cleanup, fireEvent, screen, waitFor } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { BooksService } from "../../../../src/client";
import { book, renderAt } from "../../../fixtures";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

test("creating a book goes to its page", async () => {
  vi.spyOn(BooksService, "createBook").mockResolvedValue({
    data: book,
  } as never);
  vi.spyOn(BooksService, "readBook").mockResolvedValue({ data: book } as never);
  const router = renderAt("/books/new");

  fireEvent.change(await screen.findByRole("textbox", { name: /ISBN/ }), {
    target: { value: book.isbn },
  });
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));

  await waitFor(() =>
    expect(router.state.location.pathname).toBe(`/books/${book.isbn}`),
  );
});
