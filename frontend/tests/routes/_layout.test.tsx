/** @file Tests for the layout around every page. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { renderAt } from "../fixtures";

test('the header\'s "ISBNWatch" links to the index page', async () => {
  renderAt("/");

  const link = await screen.findByRole("link", { name: "ISBNWatch" });

  expect(link.getAttribute("href")).toBe("/");
});
