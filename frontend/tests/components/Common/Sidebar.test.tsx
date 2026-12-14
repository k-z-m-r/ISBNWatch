/** @file Tests for the collapsible navbar on the left of every page. */

import { fireEvent, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { Sidebar } from "../../../src/components/Common/Sidebar";
import { renderWithProviders } from "../../fixtures";

test("the navbar starts collapsed", async () => {
  renderWithProviders(<Sidebar />);

  await screen.findByRole("button", { name: "Expand navbar" });

  expect(screen.queryByRole("link", { name: "Books" })).toBeNull();
});

test("expanded, the Books link points at /books", async () => {
  renderWithProviders(<Sidebar />);
  fireEvent.click(await screen.findByRole("button", { name: "Expand navbar" }));

  const link = screen.getByRole("link", { name: "Books" });

  expect(link.getAttribute("href")).toBe("/books");
});

test("the arrow collapses the expanded navbar", async () => {
  renderWithProviders(<Sidebar />);
  fireEvent.click(await screen.findByRole("button", { name: "Expand navbar" }));
  fireEvent.click(screen.getByRole("button", { name: "Collapse navbar" }));

  expect(screen.queryByRole("link", { name: "Books" })).toBeNull();
});
