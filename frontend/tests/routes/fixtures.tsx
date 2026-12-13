/** @file A dummy book and a render helper shared by the route tests. */

import { ChakraProvider, defaultSystem } from "@chakra-ui/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import {
  createMemoryHistory,
  createRouter,
  RouterProvider,
} from "@tanstack/react-router";
import { render } from "@testing-library/react";
import { routeTree } from "../../src/routeTree.gen";

/** A dummy book, with a cover, as the API returns it. */
export const book = {
  id: "00000000-0000-0000-0000-000000000000",
  isbn: "9780000000002",
  title: "A Book",
  author: "An Author",
  imageUrl: "https://example.com/cover.jpg",
};

/** Render the app at `path`, without retrying failed calls, and return its router. */
export function renderAt(path: string) {
  const router = createRouter({
    routeTree,
    history: createMemoryHistory({ initialEntries: [path] }),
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
  return router;
}
