/** @file Tests for the books page. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { BooksService } from "../../../../src/client";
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
    expect(router.state.location.search).toEqual({ page: 2 }),
  );
});
