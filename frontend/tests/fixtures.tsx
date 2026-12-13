/** @file Dummy data and render helpers shared by the tests. */

import { ChakraProvider, defaultSystem } from "@chakra-ui/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import {
  createMemoryHistory,
  createRouter,
  RouterProvider,
} from "@tanstack/react-router";
import { render } from "@testing-library/react";
import type { ReactNode } from "react";
import { routeTree } from "../src/routeTree.gen";

/** A dummy schema, shaped like the generated ones. */
export const ThingSchema = {
  properties: {
    name: { type: "string", title: "Name", description: "The thing's name." },
    note: { type: "string", title: "Note", description: "A note about it." },
  },
  type: "object",
  required: ["name"],
} as const;

/** A dummy book, with a cover, as the API returns it. */
export const book = {
  id: "00000000-0000-0000-0000-000000000000",
  isbn: "9780000000002",
  title: "A Book",
  author: "An Author",
  imageUrl: "https://example.com/cover.jpg",
};

/** Render a component inside the app's Chakra provider. */
export function renderWithChakra(ui: ReactNode) {
  return render(<ChakraProvider value={defaultSystem}>{ui}</ChakraProvider>);
}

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
