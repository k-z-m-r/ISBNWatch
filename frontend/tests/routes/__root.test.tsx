/** @file Tests for the root route, around every page. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test } from "vitest";
import { BooksService } from "@/client";
import { mockService, renderAt } from "../fixtures";

test("an address with no page shows the not-found page, linking home", async () => {
  renderAt("/no-such-page");

  await screen.findByRole("heading", { name: "Page not found" });

  const link = screen.getByRole("link", { name: "Go to your books" });
  expect(link.getAttribute("href")).toBe("/");
});

test("titles the not-found page", async () => {
  renderAt("/no-such-page");

  await waitFor(() => expect(document.title).toBe("Not found · ISBNWatch"));
});

test("leaving the not-found page shows only the next page's title", async () => {
  mockService(BooksService, "readBooks", { count: 0, items: [] });
  renderAt("/no-such-page");

  fireEvent.click(
    await screen.findByRole("link", { name: "Go to your books" }),
  );

  await waitFor(() => expect(document.title).toBe("Books · ISBNWatch"));
  expect(document.head.querySelectorAll("title")).toHaveLength(1);
});
