/** @file Tests for the books page. */

import { ChakraProvider, defaultSystem } from "@chakra-ui/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import {
  createMemoryHistory,
  createRouter,
  RouterProvider,
} from "@tanstack/react-router";
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
} from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { BooksService } from "../../../../src/client";
import { routeTree } from "../../../../src/routeTree.gen";

afterEach(() => {
  cleanup();
  vi.restoreAllMocks();
});

/** A dummy book, as the API returns it. */
const book = {
  id: "00000000-0000-0000-0000-000000000000",
  isbn: "9780000000002",
  title: "A Book",
  author: "An Author",
  imageUrl: null,
};

/** Make `readBooks` answer with the dummy book, out of `count` books. */
function mockReadBooks(count: number) {
  vi.spyOn(BooksService, "readBooks").mockResolvedValue({
    data: { count, items: [book] },
  } as never);
}

/** Render the app at `/books`, and return its router. */
function renderBooksPage() {
  const router = createRouter({
    routeTree,
    history: createMemoryHistory({ initialEntries: ["/books"] }),
  });
  render(
    <ChakraProvider value={defaultSystem}>
      <QueryClientProvider client={new QueryClient()}>
        <RouterProvider router={router} />
      </QueryClientProvider>
    </ChakraProvider>,
  );
  return router;
}

test("shows the Books and Create tabs, with Books selected", async () => {
  renderBooksPage();

  const books = await screen.findByRole("tab", { name: "Books" });

  expect(books.getAttribute("aria-selected")).toBe("true");
  expect(screen.getByRole("tab", { name: "Create" })).toBeDefined();
});

test("the Create tab shows the form to add a book", async () => {
  renderBooksPage();

  fireEvent.click(await screen.findByRole("tab", { name: "Create" }));

  expect(await screen.findByRole("textbox", { name: /ISBN/ })).toBeDefined();
});

test("clicking a book goes to its page", async () => {
  mockReadBooks(1);
  vi.spyOn(BooksService, "readBook").mockResolvedValue({ data: book } as never);
  const router = renderBooksPage();

  fireEvent.click(await screen.findByText("A Book"));

  await waitFor(() =>
    expect(router.state.location.pathname).toBe(`/books/${book.isbn}`),
  );
});

test("changing the page puts it in the URL", async () => {
  mockReadBooks(21);
  const router = renderBooksPage();

  fireEvent.click(await screen.findByRole("button", { name: "Next page" }));

  await waitFor(() =>
    expect(router.state.location.search).toEqual({ page: 2 }),
  );
});
