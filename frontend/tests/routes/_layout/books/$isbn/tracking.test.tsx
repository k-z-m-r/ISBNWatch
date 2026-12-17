/** @file Tests for the book's Tracking tab. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { InterestsService } from "@/client";
import { book, mockService, renderAt } from "../../../../fixtures";

/** A dummy interest of the dummy book, as the API returns it. */
function interest(id: string, storeFront: string, active: boolean) {
  return { id, isbn: book.isbn, storeFront, active };
}

test("ticks each store front whose current interest is active", async () => {
  // Oldest first, as the API lists them: Barnes and Noble's active interest
  // wins over its newer inactive one, and eBay has only inactive ones.
  mockService(InterestsService, "readInterests", {
    count: 4,
    items: [
      interest("1", "Barnes and Noble", true),
      interest("2", "Barnes and Noble", false),
      interest("3", "eBay", false),
      interest("4", "eBay", false),
    ],
  });
  renderAt(`/books/${book.isbn}/tracking`);

  const barnesAndNoble = await screen.findByRole("checkbox", {
    name: "Barnes and Noble",
  });
  const ebay = screen.getByRole("checkbox", { name: "eBay" });

  expect((barnesAndNoble as HTMLInputElement).checked).toBe(true);
  expect((ebay as HTMLInputElement).checked).toBe(false);
});
