/** @file Tests for the book page. */

import { ChakraProvider, defaultSystem } from "@chakra-ui/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import {
  createMemoryHistory,
  createRouter,
  RouterProvider,
} from "@tanstack/react-router";
import { cleanup, render, screen } from "@testing-library/react";
import { AxiosError, type AxiosResponse } from "axios";
import { afterEach, expect, test, vi } from "vitest";
import { BooksService } from "../../../../src/client";
import { routeTree } from "../../../../src/routeTree.gen";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

/** A dummy book, with a cover. */
const book = {
  id: "00000000-0000-0000-0000-000000000000",
  isbn: "9780000000002",
  title: "A Book",
  author: "An Author",
  imageUrl: "https://example.com/cover.jpg",
};

/** Make `readBook` answer with `result`, or fail with it if it's an error. */
function mockReadBook(result: object) {
  const readBook = vi.spyOn(BooksService, "readBook");
  if (result instanceof Error) {
    readBook.mockRejectedValue(result);
  } else {
    readBook.mockResolvedValue({ data: result } as never);
  }
}

/** Render the app at the dummy book's page, without retrying failed calls. */
function renderBookPage() {
  const router = createRouter({
    routeTree,
    history: createMemoryHistory({
      initialEntries: [`/books/${book.isbn}`],
    }),
  });
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <ChakraProvider value={defaultSystem}>
      <QueryClientProvider client={queryClient}>
        <RouterProvider router={router} />
      </QueryClientProvider>
    </ChakraProvider>,
  );
}

test("shows the book's info and cover", async () => {
  mockReadBook(book);
  renderBookPage();

  const cover = await screen.findByRole("img", { name: "Cover of A Book" });

  expect(cover.getAttribute("src")).toBe(book.imageUrl);
  expect(screen.getByText("A Book")).toBeDefined();
  expect(screen.getByText("An Author")).toBeDefined();
  expect(screen.getByText(book.isbn)).toBeDefined();
});

test("shows no cover when the book has none", async () => {
  mockReadBook({ ...book, imageUrl: null });
  renderBookPage();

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
  renderBookPage();

  expect(await screen.findByText("Book not found")).toBeDefined();
});
