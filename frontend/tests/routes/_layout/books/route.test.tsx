/** @file Tests for the layout around the books pages. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { renderAt } from "../../../fixtures";

test("selects the tab of the current page", async () => {
  renderAt("/books/new");

  const create = await screen.findByRole("tab", { name: "Create" });

  expect(create.getAttribute("aria-selected")).toBe("true");
});
