/** @file Tests for `Link`. */

import { ChakraProvider, defaultSystem } from "@chakra-ui/react";
import {
  createMemoryHistory,
  createRootRoute,
  createRouter,
  RouterProvider,
} from "@tanstack/react-router";
import { render, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { Link } from "../../../src/components/Common/Link";

test("links to the route it's given", async () => {
  const router = createRouter({
    routeTree: createRootRoute({ component: () => <Link to="/">Home</Link> }),
    history: createMemoryHistory({ initialEntries: ["/"] }),
  });
  render(
    <ChakraProvider value={defaultSystem}>
      <RouterProvider router={router} />
    </ChakraProvider>,
  );

  const link = await screen.findByRole("link", { name: "Home" });

  expect(link.getAttribute("href")).toBe("/");
});
