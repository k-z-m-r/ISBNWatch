/** @file Tests for the page for adding a book. */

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

/** Render the app at `/books/new`, and return its router. */
function renderNewBookPage() {
  const router = createRouter({
    routeTree,
    history: createMemoryHistory({ initialEntries: ["/books/new"] }),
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

test("creating a book goes to its page", async () => {
  vi.spyOn(BooksService, "createBook").mockResolvedValue({
    data: book,
  } as never);
  vi.spyOn(BooksService, "readBook").mockResolvedValue({ data: book } as never);
  const router = renderNewBookPage();

  fireEvent.change(await screen.findByRole("textbox", { name: /ISBN/ }), {
    target: { value: book.isbn },
  });
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));

  await waitFor(() =>
    expect(router.state.location.pathname).toBe(`/books/${book.isbn}`),
  );
});
