/** @file Tests for the layout around every page. */

import { fireEvent, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { BooksService } from "@/client";
import { mockService, renderAt } from "../fixtures";

test("the header's logo links to the index page", async () => {
  renderAt("/");

  const link = await screen.findByRole("link", { name: "ISBNWatch" });

  expect(link.getAttribute("href")).toBe("/");
});

test("dark mode stays on after going to another page", async () => {
  mockService(BooksService, "readBooks", { count: 0, items: [] });
  renderAt("/books");

  fireEvent.click(
    await screen.findByRole("button", { name: "Switch to dark mode" }),
  );
  fireEvent.click(screen.getByRole("tab", { name: "Create" }));

  await screen.findByRole("button", { name: "Switch to light mode" });
  expect(document.documentElement.classList.contains("dark")).toBe(true);
});

test("a saved dark theme is used on load", async () => {
  // `next-themes` saves the theme under `theme`.
  localStorage.setItem("theme", "dark");
  mockService(BooksService, "readBooks", { count: 0, items: [] });
  renderAt("/books");

  await screen.findByRole("button", { name: "Switch to light mode" });
  expect(document.documentElement.classList.contains("dark")).toBe(true);
});
