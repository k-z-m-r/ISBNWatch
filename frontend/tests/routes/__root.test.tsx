/** @file Tests for the root route, around every page. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { renderAt } from "../fixtures";

test("an address with no page shows the not-found page, linking home", async () => {
  renderAt("/no-such-page");

  await screen.findByRole("heading", { name: "Page not found" });

  const link = screen.getByRole("link", { name: "Go to your books" });
  expect(link.getAttribute("href")).toBe("/");
});
