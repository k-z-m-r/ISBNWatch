/** @file Tests for the books page. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { BooksService } from "@/client";
import { book, mockService, renderAt } from "../../../fixtures";

test("clicking a book goes to its page", async () => {
  mockService(BooksService, "readBooks", { count: 1, items: [book] });
  mockService(BooksService, "readBook", book);
  const router = renderAt("/books");

  fireEvent.click(await screen.findByText("A Book"));

  await waitFor(() =>
    expect(router.state.location.pathname).toBe(`/books/${book.isbn}`),
  );
});

test("hovering a book starts loading its cover", async () => {
  mockService(BooksService, "readBooks", { count: 1, items: [book] });
  const image = vi.spyOn(window, "Image");
  renderAt("/books");

  fireEvent.mouseEnter(await screen.findByText("A Book"));

  expect(image.mock.instances[0].src).toBe(book.imageUrl);
});

test("changing the page puts it in the URL", async () => {
  mockService(BooksService, "readBooks", { count: 21, items: [book] });
  const router = renderAt("/books");

  fireEvent.click(await screen.findByRole("button", { name: "Next page" }));

  await waitFor(() =>
    expect(router.state.location.search).toEqual({ page: 2, limit: 20 }),
  );
});

test("searching sends the search to the list call, from the first page", async () => {
  mockService(BooksService, "readBooks", { count: 21, items: [book] });
  const router = renderAt("/books?page=2");

  fireEvent.click(
    await screen.findByRole("button", { name: "Search Options" }),
  );
  expect(screen.getByText("Use * as a wildcard.")).toBeDefined();
  fireEvent.change(await screen.findByLabelText("Title"), {
    target: { value: "dune*" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Search" }));

  await waitFor(() =>
    expect(router.state.location.search).toEqual({ title: "dune*", limit: 20 }),
  );
  expect(BooksService.readBooks).toHaveBeenLastCalledWith(
    expect.objectContaining({
      query: expect.objectContaining({ title: "dune*", offset: 0 }),
    }),
  );
});

test("titles the page", async () => {
  mockService(BooksService, "readBooks", { count: 0, items: [] });
  renderAt("/books");

  await waitFor(() => expect(document.title).toBe("Books · ISBNWatch"));
});
