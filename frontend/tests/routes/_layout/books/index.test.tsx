/** @file Tests for the books page. */

import { ChakraProvider, defaultSystem } from "@chakra-ui/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import {
  createMemoryHistory,
  createRouter,
  RouterProvider,
} from "@tanstack/react-router";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { routeTree } from "../../../../src/routeTree.gen";

afterEach(cleanup);

/** Render the app at `/books`. */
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
