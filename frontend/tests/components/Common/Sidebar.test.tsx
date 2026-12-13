/** @file Tests for the collapsible navbar on the left of every page. */

import { ChakraProvider, defaultSystem } from "@chakra-ui/react";
import {
  createMemoryHistory,
  createRootRoute,
  createRouter,
  RouterProvider,
} from "@tanstack/react-router";
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { Sidebar } from "../../../src/components/Common/Sidebar";

afterEach(cleanup);

/** Render the navbar alone, at `/`. */
function renderSidebar() {
  const router = createRouter({
    routeTree: createRootRoute({ component: Sidebar }),
    history: createMemoryHistory({ initialEntries: ["/"] }),
  });
  render(
    <ChakraProvider value={defaultSystem}>
      <RouterProvider router={router} />
    </ChakraProvider>,
  );
}

test("the navbar starts collapsed", async () => {
  renderSidebar();

  await screen.findByRole("button", { name: "Expand navbar" });

  expect(screen.queryByRole("link", { name: "Books" })).toBeNull();
});

test("expanded, the Books link points at /books", async () => {
  renderSidebar();
  fireEvent.click(await screen.findByRole("button", { name: "Expand navbar" }));

  const link = screen.getByRole("link", { name: "Books" });

  expect(link.getAttribute("href")).toBe("/books");
});

test("the arrow collapses the expanded navbar", async () => {
  renderSidebar();
  fireEvent.click(await screen.findByRole("button", { name: "Expand navbar" }));
  fireEvent.click(screen.getByRole("button", { name: "Collapse navbar" }));

  expect(screen.queryByRole("link", { name: "Books" })).toBeNull();
});
