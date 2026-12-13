/** @file Tests for the layout around every page. */

import { ChakraProvider, defaultSystem } from "@chakra-ui/react";
import {
  createMemoryHistory,
  createRouter,
  RouterProvider,
} from "@tanstack/react-router";
import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { routeTree } from "../../src/routeTree.gen";

test('the header\'s "ISBNWatch" links to the index page', async () => {
  const router = createRouter({
    routeTree,
    history: createMemoryHistory({ initialEntries: ["/"] }),
  });
  render(
    <ChakraProvider value={defaultSystem}>
      <RouterProvider router={router} />
    </ChakraProvider>,
  );

  const link = await screen.findByRole("link", { name: "ISBNWatch" });

  expect(link.getAttribute("href")).toBe("/");
});
