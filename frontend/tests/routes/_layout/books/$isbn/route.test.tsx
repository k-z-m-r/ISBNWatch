/** @file Tests for the layout around a book's pages. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { book, renderAt } from "../../../../fixtures";

test("selects the tab of the current page", async () => {
  renderAt(`/books/${book.isbn}/prices`);

  const prices = await screen.findByRole("tab", { name: "Prices" });

  expect(prices.getAttribute("aria-selected")).toBe("true");
});
